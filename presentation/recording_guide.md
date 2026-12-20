# Voice Recording Guide

Each group member records **one WAV file per assigned segment** into `presentation/audio/`. The build script (`presentation/build.py --final`) automatically sets each segment's length from your real WAV duration and normalizes loudness across all five speakers.

---

## Recording Rules & Tips

1. **Quiet room:** Close windows and fans; silence phones and desktop notifications.
2. **Same mic & distance:** Use one consistent mic setup (headset or phone mic ~15–20 cm from your mouth). Keep the distance steady.
3. **1 take per segment (WAV format):** Export or convert each segment as `.wav` in `presentation/audio/` using the exact filename below.
4. **1 second of silence at both ends:** Wait 1 full second before speaking and 1 full second after your last word before stopping.
5. **Steady pace (~130 WPM):** Speak clearly and naturally.
6. **If you run over your target time:** Re-record tighter—trim pauses or extra words rather than rushing through the lines. Keep the total group runtime well under 15:00 (hard ceiling 14:30).

---

## Expected Files & Target Durations (Alphabetical by Surname)

| Member | File Path | Segment | Est. Speech | Target Time | Max Recommended |
|:---|:---|:---|---:|---:|---:|
| Emmanuel Aguilar | `presentation/audio/aguilar_seg3.wav` | Seg 3: Case 2 (Queue) | 1:58 | 2:05 (125s) | 2:15 |
| Marisol B. Dubpaleg | `presentation/audio/dubpaleg_seg4.wav` | Seg 4: Case 3 (Binary Tree) | 1:49 | 1:55 (115s) | 2:05 |
| Marisol B. Dubpaleg | `presentation/audio/dubpaleg_seg7.wav` | Seg 7: Architecture | 0:48 | 0:50 (50s) | 0:55 |
| Jayson Cris Mamaril | `presentation/audio/mamaril_seg6.wav` | Seg 6: Case 5 (Hanoi) | 1:53 | 2:00 (120s) | 2:10 |
| Jayson Cris Mamaril | `presentation/audio/mamaril_seg8.wav` | Seg 8: Code Quality | 0:45 | 0:50 (50s) | 0:55 |
| Cielle Mae Peñamora | `presentation/audio/penamora_seg1.wav` | Seg 1: Intro & Overview | 0:54 | 0:55 (55s) | 1:05 |
| Cielle Mae Peñamora | `presentation/audio/penamora_seg2.wav` | Seg 2: Case 1 (Stack) | 1:49 | 1:55 (115s) | 2:05 |
| Cristian Talidong | `presentation/audio/talidong_seg5.wav` | Seg 5: Case 4 (BST) | 1:53 | 2:00 (120s) | 2:10 |
| Cristian Talidong | `presentation/audio/talidong_seg9.wav` | Seg 9: Team & Closing | 0:30 | 0:35 (35s) | 0:40 |

> **Verify anytime:** Run `python presentation/build.py --check` to check which WAVs are present, their exact durations, and the projected total runtime.
