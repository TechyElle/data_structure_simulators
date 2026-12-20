"""Build tool for the DSA group video presentation."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from PIL import ImageFont
import re
import shutil
import subprocess
import sys


PRES_DIR = Path(__file__).resolve().parent
ROOT_DIR = PRES_DIR.parent
DEMO_DIR = ROOT_DIR / "demo"
AUDIO_DIR = PRES_DIR / "audio"
CARDS_DIR = PRES_DIR / "_cards"
TMP_DIR = PRES_DIR / "_tmp"
SCRIPT_PATH = PRES_DIR / "script.md"

def resolve_font(bold: bool = False) -> str:
    """Select a usable font, preserving Segoe UI on Windows."""
    windows_font = Path("C:/Windows/Fonts") / (
        "segoeuib.ttf" if bold else "segoeui.ttf"
    )
    candidates = [
        windows_font,
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold
             else "C:/Windows/Fonts/arial.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf" if bold
             else "/Library/Fonts/Arial.ttf"),
        Path("/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf" if bold
             else "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.as_posix().replace(":", r"\\:")
    fallback = ImageFont.load_default()
    fallback_path = getattr(fallback, "path", None)
    if fallback_path and Path(fallback_path).is_file():
        return Path(fallback_path).as_posix().replace(":", r"\\:")
    return "Arial"


FONT_REG = resolve_font()
FONT_BOLD = resolve_font(bold=True)

WARN_SECONDS = 14 * 60 + 30   # 14:30 hard ceiling warning
MAX_SECONDS = 15 * 60         # 15:00 strict limit


@dataclass(frozen=True)
class SegmentSpec:
    """Configuration for one presentation segment."""

    num: int
    title: str
    speaker: str
    audio_file: str
    planned_sec: float
    kind: str           # "card", "clip", or "tree_combo"
    source_rel: str     # relative to CARDS_DIR or DEMO_DIR
    card_rel: str = ""  # secondary card for tree_combo


SEGMENTS: tuple[SegmentSpec, ...] = (
    SegmentSpec(
        1, "Intro & Project Overview", "Cielle Mae Peñamora",
        "penamora_seg1.wav", 55.0, "card", "title_card.png",
    ),
    SegmentSpec(
        2, "Case 1: Parking Lot (Stack, LIFO)", "Cielle Mae Peñamora",
        "penamora_seg2.wav", 115.0, "clip", "parking_lot_stack_demo.mp4",
    ),
    SegmentSpec(
        3, "Case 2: Parking Lot (Queue, FIFO)", "Emmanuel Aguilar",
        "aguilar_seg3.wav", 125.0, "clip", "parking_lot_queue_demo.mp4",
    ),
    SegmentSpec(
        4, "Case 3: Binary Tree Traversal", "Marisol B. Dubpaleg",
        "dubpaleg_seg4.wav", 115.0, "tree_combo",
        "binary_tree_traversal_demo.mp4", "tree_explainer.png",
    ),
    SegmentSpec(
        5, "Case 4: Binary Search Tree", "Cristian Talidong",
        "talidong_seg5.wav", 120.0, "clip", "binary_search_tree_demo.mp4",
    ),
    SegmentSpec(
        6, "Case 5: Towers of Hanoi", "Jayson Cris Mamaril",
        "mamaril_seg6.wav", 120.0, "clip", "towers_of_hanoi_demo.mp4",
    ),
    SegmentSpec(
        7, "Architecture & Data Separation", "Marisol B. Dubpaleg",
        "dubpaleg_seg7.wav", 50.0, "card", "arch_explainer.png",
    ),
    SegmentSpec(
        8, "Code Quality & Self-Test", "Jayson Cris Mamaril",
        "mamaril_seg8.wav", 50.0, "card", "quality_explainer.png",
    ),
    SegmentSpec(
        9, "Team Summary & Closing", "Cristian Talidong",
        "talidong_seg9.wav", 35.0, "card", "closing_card.png",
    ),
)


def fmt_time(seconds: float) -> str:
    """Format seconds as M:SS."""
    total = max(0, int(round(seconds)))
    mins, secs = divmod(total, 60)
    return f"{mins}:{secs:02d}"


def fmt_srt_time(seconds: float) -> str:
    """Format seconds as HH:MM:SS,mmm for SRT subtitles."""
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def probe_duration(path: Path) -> float:
    """Return media duration in seconds using ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        raise FileNotFoundError("ffprobe was not found on PATH")
    cmd = [
        ffprobe, "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


def run_ffmpeg(args: list[str]) -> None:
    """Execute ffmpeg and raise a clear error on failure."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise FileNotFoundError("ffmpeg was not found on PATH")
    cmd = [ffmpeg, "-y", "-v", "error", *args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"ffmpeg failed ({res.returncode}): {res.stderr.strip()}"
        )


def escape_drawtext(text: str) -> str:
    """Escape characters special to ffmpeg drawtext."""
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
    )


def caption_filter(spec: SegmentSpec) -> str:
    """Return the lower-third bar + speaker caption filter."""
    label = escape_drawtext(f"{spec.title}  |  Speaker: {spec.speaker}")
    return (
        f"drawbox=x=0:y=990:w=1920:h=90:color=0x162338@0.92:t=fill,"
        f"drawtext=fontfile='{FONT_BOLD}':text='{label}':"
        f"fontcolor=0xF7F3EA:fontsize=30:x=60:y=1020"
    )


def parse_script_lines() -> dict[int, list[str]]:
    """Extract spoken paragraphs per segment from presentation/script.md."""
    result: dict[int, list[str]] = {seg.num: [] for seg in SEGMENTS}
    if not SCRIPT_PATH.exists():
        return result
    current_seg: int | None = None
    for raw_line in SCRIPT_PATH.read_text(encoding="utf-8").splitlines():
        header = re.match(r"^##\s+Segment\s+(\d+):", raw_line.strip())
        if header:
            current_seg = int(header.group(1))
            continue
        if current_seg is not None and raw_line.startswith(">"):
            cleaned = raw_line[1:].strip()
            cleaned = re.sub(r"[`*]", "", cleaned)
            if cleaned:
                result[current_seg].append(cleaned)
    return result


def write_srt(durations: list[float], out_path: Path) -> None:
    """Generate presentation/captions.srt from script text and timings."""
    lines_by_seg = parse_script_lines()
    srt_blocks: list[str] = []
    idx = 1
    cursor = 0.0
    for seg, dur in zip(SEGMENTS, durations):
        paras = lines_by_seg.get(seg.num, [])
        if not paras:
            paras = [f"{seg.title} — {seg.speaker}"]
        sentences: list[str] = []
        for para in paras:
            parts = re.split(r"(?<=[.!?])\s+", para)
            sentences.extend(p.strip() for p in parts if p.strip())
        total_words = sum(len(s.split()) for s in sentences) or 1
        seg_start = cursor
        for sent in sentences:
            frac = len(sent.split()) / total_words
            chunk_dur = dur * frac
            start_t = seg_start
            end_t = seg_start + chunk_dur
            srt_blocks.append(
                f"{idx}\n{fmt_srt_time(start_t)} --> {fmt_srt_time(end_t)}\n"
                f"[{seg.speaker}] {sent}\n"
            )
            idx += 1
            seg_start = end_t
        cursor += dur
    out_path.write_text("\n".join(srt_blocks), encoding="utf-8")


def render_card_video(
    card_path: Path, duration: float, cap_vf: str, out_path: Path
) -> None:
    """Render a static PNG card into a 1080p30 video segment."""
    vf = (
        f"scale=1920:990:force_original_aspect_ratio=decrease,"
        f"pad=1920:1080:(ow-iw)/2:(990-ih)/2:color=0x0F1B2D,"
        f"fps=30,{cap_vf}"
    )
    run_ffmpeg([
        "-loop", "1", "-t", f"{duration:.3f}", "-i", str(card_path),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-pix_fmt", "yuv420p", "-an", str(out_path),
    ])


def render_clip_video(
    clip_path: Path, duration: float, cap_vf: str, out_path: Path
) -> None:
    """Adapt a demo clip to target duration (max 1.5x slow + end hold)."""
    clip_dur = probe_duration(clip_path)
    slow_factor = min(1.5, max(1.0, duration / clip_dur))
    played_dur = clip_dur * slow_factor
    hold_dur = max(0.0, duration - played_dur) + 1.0
    vf = (
        f"setpts={slow_factor:.4f}*PTS,"
        f"scale=1920:990:force_original_aspect_ratio=decrease,"
        f"pad=1920:1080:(ow-iw)/2:(990-ih)/2:color=0x0F1B2D,"
        f"fps=30,tpad=stop_mode=clone:stop_duration={hold_dur:.3f},"
        f"trim=duration={duration:.3f},{cap_vf}"
    )
    run_ffmpeg([
        "-i", str(clip_path), "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-pix_fmt", "yuv420p", "-an", str(out_path),
    ])


def render_tree_combo(
    spec: SegmentSpec, duration: float, out_path: Path
) -> None:
    """Play binary tree clip (max 1.5x slow) then switch to explainer card."""
    clip_path = DEMO_DIR / spec.source_rel
    card_path = CARDS_DIR / spec.card_rel
    cap_vf = caption_filter(spec)

    clip_part = min(35.0, round(duration * 0.32, 2))
    card_part = max(5.0, duration - clip_part)

    part1 = TMP_DIR / f"seg{spec.num}_part1.mp4"
    part2 = TMP_DIR / f"seg{spec.num}_part2.mp4"
    render_clip_video(clip_path, clip_part, cap_vf, part1)
    render_card_video(card_path, card_part, cap_vf, part2)

    concat_list = TMP_DIR / f"seg{spec.num}_list.txt"
    concat_list.write_text(
        f"file '{part1.as_posix()}'\nfile '{part2.as_posix()}'\n",
        encoding="ascii",
    )
    run_ffmpeg([
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c", "copy", str(out_path),
    ])


def render_segment_video(
    spec: SegmentSpec, duration: float, out_path: Path
) -> None:
    """Render one segment's video track."""
    cap_vf = caption_filter(spec)
    if spec.kind == "card":
        render_card_video(CARDS_DIR / spec.source_rel, duration, cap_vf, out_path)
    elif spec.kind == "clip":
        render_clip_video(DEMO_DIR / spec.source_rel, duration, cap_vf, out_path)
    elif spec.kind == "tree_combo":
        render_tree_combo(spec, duration, out_path)
    else:
        raise ValueError(f"Unknown segment kind: {spec.kind}")


def normalize_audio(wav_path: Path, out_aac: Path) -> None:
    """Loudness-normalize a speaker WAV to -16 LUFS AAC."""
    run_ffmpeg([
        "-i", str(wav_path),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
        str(out_aac),
    ])


def mode_check() -> int:
    """Check all expected WAV recordings and project total runtime."""
    print(f"{'Seg':<4} {'File':<22} {'Status':<10} {'Actual':<8} {'Slot':<8} Speaker")
    print("-" * 80)
    total_sec = 0.0
    missing = 0
    for seg in SEGMENTS:
        wav = AUDIO_DIR / seg.audio_file
        if wav.exists():
            dur = probe_duration(wav)
            status = "OK"
            actual_str = fmt_time(dur)
            used = dur
        else:
            status = "MISSING"
            actual_str = "--"
            used = seg.planned_sec
            missing += 1
        total_sec += used
        print(
            f"{seg.num:<4} {seg.audio_file:<22} {status:<10} "
            f"{actual_str:<8} {fmt_time(seg.planned_sec):<8} {seg.speaker}"
        )
    print("-" * 80)
    print(
        f"Projected total runtime: {fmt_time(total_sec)} ({total_sec:.1f}s) "
        f"| Missing recordings: {missing}/{len(SEGMENTS)}"
    )
    if total_sec >= MAX_SECONDS:
        print("FAIL: Projected runtime is 15:00 or more!")
        return 1
    if total_sec > WARN_SECONDS:
        print("WARNING: Projected runtime exceeds 14:30 hard ceiling.")
    else:
        print("OK: Projected runtime is within 14:30 ceiling.")
    return 0


def build_video(use_real_audio: bool) -> int:
    """Assemble draft_silent.mp4 or final_presentation.mp4."""
    durations: list[float] = []
    if use_real_audio:
        missing = [
            seg.audio_file
            for seg in SEGMENTS
            if not (AUDIO_DIR / seg.audio_file).exists()
        ]
        if missing:
            print("ERROR: Missing recorded WAV file(s) in presentation/audio/:")
            for name in missing:
                print(f"  - {name}")
            return 1
        durations = [
            probe_duration(AUDIO_DIR / seg.audio_file) for seg in SEGMENTS
        ]
        total = sum(durations)
        if total >= MAX_SECONDS:
            print(
                f"ERROR: Final runtime {fmt_time(total)} ({total:.1f}s) "
                f"is 15:00 or more. Refusing to build."
            )
            return 1
    else:
        durations = [seg.planned_sec for seg in SEGMENTS]

    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR, ignore_errors=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    try:
        seg_files: list[Path] = []
        for seg, dur in zip(SEGMENTS, durations):
            vid_only = TMP_DIR / f"seg{seg.num}_v.mp4"
            render_segment_video(seg, dur, vid_only)
            if use_real_audio:
                aud_aac = TMP_DIR / f"seg{seg.num}_a.m4a"
                normalize_audio(AUDIO_DIR / seg.audio_file, aud_aac)
                muxed = TMP_DIR / f"seg{seg.num}_mux.mp4"
                run_ffmpeg([
                    "-i", str(vid_only), "-i", str(aud_aac),
                    "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "copy", "-shortest",
                    str(muxed),
                ])
                seg_files.append(muxed)
            else:
                seg_files.append(vid_only)

        concat_path = TMP_DIR / "concat_all.txt"
        concat_path.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in seg_files) + "\n",
            encoding="ascii",
        )
        out_name = "final_presentation.mp4" if use_real_audio else "draft_silent.mp4"
        out_path = PRES_DIR / out_name
        run_ffmpeg([
            "-f", "concat", "-safe", "0", "-i", str(concat_path),
            "-c", "copy", "-movflags", "+faststart", str(out_path),
        ])
        write_srt(durations, PRES_DIR / "captions.srt")
        final_dur = probe_duration(out_path)
        print(
            f"Built {out_path.relative_to(ROOT_DIR)} "
            f"({fmt_time(final_dur)}, {final_dur:.2f}s) "
            f"and presentation/captions.srt"
        )
        return 0
    finally:
        if TMP_DIR.exists():
            shutil.rmtree(TMP_DIR, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build tool for the DSA group video presentation."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--check", action="store_true",
        help="Check WAV recordings and projected total runtime.",
    )
    group.add_argument(
        "--draft", action="store_true",
        help="Build presentation/draft_silent.mp4 using planned durations.",
    )
    group.add_argument(
        "--final", action="store_true",
        help="Build presentation/final_presentation.mp4 from real WAVs.",
    )
    args = parser.parse_args()
    if args.check:
        return mode_check()
    if args.draft:
        return build_video(use_real_audio=False)
    return build_video(use_real_audio=True)


if __name__ == "__main__":
    sys.exit(main())
