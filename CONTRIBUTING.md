# Coding Standards & Contribution Guidelines

Welcome! To maintain code quality, maintainability, and clean architecture across our repositories, all contributors must strictly adhere to these guidelines. Pull Requests (PRs) that do not follow these rules will be requested to change.

---

## 1. Repository & Git Workflow

### 1.1 Repository Naming
* **Convention:** Always use lowercase `snake_case`.
* **Prohibitions:** Never use abstract or generic names like `Assignment1`, `OOP`, or `Program1`.
* **Requirement:** The name must clearly describe the specific mechanism or function of the project.
  * *Correct:* `mouse_using_eyes`
  * *Incorrect:* `Assignment_1_OOP`

### 1.2 Git Workflow Sequence
Use Git Bash or a standard terminal to execute operations exactly in this sequence:

1. **Clone and Enter Workspace:**
   ```bash
   git clone git@github.com:your_username/mouse_using_eyes.git
   cd mouse_using_eyes
   ```
2. **Launch Environment:**
   ```bash
   code .
   ```
3. **Stage Specific Functional Changes:**
   ```bash
   git status
   git add mouse_using_eyes.py
   ```
4. **Commit Functional Milestones:** Commit early and often whenever you complete a logical milestone. Write short, high-context messages describing the change:
   ```bash
   git commit -m "Implement eye tracking calibration matrix"
   ```
5. **Synchronize Remote Trunk:**
   ```bash
   git push
   ```

---

## 2. Naming Conventions & Casing

All codebase elements must follow these casing definitions exactly to preserve clarity:

| Code Element | Case Style | Pattern Definition | Example / Constraints |
| :--- | :--- | :--- | :--- |
| **Directory / Folder** | `snake_case` | `lowercase_with_underscores` | `eye_detector/` |
| **Source File (`.py`)**| `snake_case` | `lowercase_with_underscores` | `eye_detector.py` (No generic titles) |
| **Class Name** | `PascalCase`| `CapitalizedCompoundWords` | `MouseUsingEyes` |
| **Method / Function** | `snake_case` | `lowercase_with_underscores` | `calculate_pupil_center()` |
| **Variable Name** | `snake_case` | `lowercase_with_underscores` | `my_age` (**Single letters like `a`, `b`, `c` are banned**) |

### Quick Reference Table
* **PascalCase:** `MouseUsingEyes`
* **camelCase:** `mouseUsingEyes`
* **snake_case:** `mouse_using_eyes`
* **kebab-case:** `mouse-using-eyes` *(Strictly forbidden in native Python files/folders)*

---

## 3. Architectural Design Rules

### 3.1 Object-Oriented Integration (OOP)
All production features must be structured within classes. Avoid flat, unstructured procedural code scripts. Use encapsulation to manage states and behaviors safely.

### 3.2 Data Separation Architecture
Every feature module must be partitioned into exactly two distinct types of files:
1. **The Data Holder File:** A declarative file designed solely to store state, data structures, or configuration objects. It must not contain processing or business logic (e.g., `user_data.py`).
2. **The Execution Engine File:** An operational script that imports the Data Holder, handles execution flow, and processes application logic (e.g., `age_processor.py`).

**Where things go:**
* The Data Holder may contain constants, theme/config values, and plain data classes (e.g., `@dataclass`).
* Any class with behavior (e.g., a `Stack` with `push()` / `pop()`) belongs in the Execution Engine File, even if it is a "data structure".
* If the Data Holder needs that class only for type hints, import it under `if TYPE_CHECKING:` so the two files never import each other at runtime.

### 3.3 Strict Try-Catch Perimeter
* Every functional boundary, mathematical routine, or data stream must be wrapped inside defensive `try-except` blocks.
* Applications are forbidden from crashing with an unhandled, raw Python traceback. Always catch targeted system errors first before a fallback root exception.
* A low-level class (e.g., `Stack.push()`) may raise on misuse (such as `OverflowError`), as long as the caller that uses it catches that error inside its own `try-except`.

### 3.4 Code Dimensional Geometry (PEP 8 Lines)
* **Executable Code:** Keep lines to a maximum of **79 characters**.
* **Comments & Docstrings:** Keep text lines to a maximum of **72 characters**.

---

## 4. Documentation & Commenting Style

### 4.1 Human-Centric Style over Tutorial Text
* Write short, plain-spoken, conversational inline comments describing *intent* or *outcome*.
* Do **not** use academic formatting, tutorial language, or sequential step-numbering (e.g., `# Step 1: Initialize code`).

* **Incorrect (Tutorial Style):**
  ```python
  # Step 3.2: Check if the modulo division of future_age divided by 2 equals zero to find the parity
  if future_age % 2 == 0:
  ```
* **Correct (Human-Centric Style):**
  ```python
  # check for even remainder
  if future_age % 2 == 0:
  ```

---

## 5. Reference Blueprint Implementation

### 5.1 Data Holder Architecture (`user_data.py`)
```python
# user_data.py

class UserProfile:
    '''Holds structured profile entity states and configuration data.'''

    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age
```

### 5.2 Operational Engine Architecture (`age_processor.py`)
```python
# age_processor.py
from user_data import UserProfile


class AgeProcessor:
    '''Orchestrates runtime calculations and milestone analytics.'''

    def __init__(self, profile: UserProfile):
        self.profile = profile

    def display_milestones(self) -> None:
        try:
            print(f"User Profile Loaded: {self.profile.name}")

            # loop through the next 3 years
            for year in range(1, 4):
                future_age = self.profile.age + year

                # check for even remainder
                if future_age % 2 == 0:
                    parity = "even"
                else:
                    parity = "odd"
                print(
                    f"In {year} year(s), age will be "
                    f"{future_age} ({parity})"
                )

        except AttributeError as error:
            print(f"Data configuration mismatch: {error}")
        except Exception as error:
            print(f"Engine failure during processing loop: {error}")


if __name__ == "__main__":
    try:
        # capture interactive environment variables
        input_name = input("Enter your name: ").strip()
        input_age = int(input("Enter your age: "))

        # operational setup and instantiation
        user = UserProfile(name=input_name, age=input_age)
        processor = AgeProcessor(profile=user)

        # execute logic stream
        processor.display_milestones()

    except ValueError:
        print("Input Error: Numerical configuration required for age field.")
    except Exception as general_error:
        print(f"Runtime operational failure: {general_error}")
```
