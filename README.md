#                                                           UPSC High-Intensity Progress Tracker

Video Demo: https://youtu.be/G24gf_vgyFg

#### Description:
The **UPSC High-Intensity Progress Tracker** is a streamlined, terminal-based software utility engineered to solve a critical real-world challenge for civil services aspirants: eliminating the structural and mental friction of daily syllabus tracking.

Traditional tracking methods rely heavily on manual spreadsheets or dense note-taking routines, which often consume valuable cognitive energy. This application automates logging by operating on a dynamic, weekday-restricted schedule, checking input entries against an integrated relational database layout, defending historical records with smart validation checks, and outputting focused, module-specific analytics upon exit.

---

## 🛠️ Project Core Architecture & Files

The system is organized into a highly modular, decoupled architecture consisting of four essential files:

1. **`project.py`**: The central application core containing the execution loop, system time interpreters, and validation gates.
2. **`test_project.py`**: A robust, automated test suite built with `pytest` that fully verifies edge cases for every functional module in the core.
3. **`syllabus.csv`**: The master relational database structured in a clean 4-column relational layout (`subject,module,micro_topic,source`) mapping specific chapters directly to general studies papers.
4. **`study_log.csv`**: A continuous, append-only historical data ledger that automatically captures every logged session timestamp, progress depth, and duration metrics.

---

## 🚀 Key Functional Features

### 📅 Dynamic Weekday Schedule Sync
The program communicates directly with the computer's system clock using Python's `datetime` module. Upon execution, it dynamically fetches the current day of the week and loads only the specific General Studies (GS) papers mapped to that day's timetable, eliminating the cognitive friction of deciding what to log.

### ⚠️ Intelligent Validation Gate & Soft Bypass
When entering a topic, the verification engine runs a case-insensitive lookup against the master syllabus database. If a user tries to log a topic belonging to a different GS paper than the current schedule focus, the loop intercepts the flow with a custom confirmation alert. The user can choose to soft-bypass this warning, which dynamically overrides and updates the metadata on the fly to route the session into its proper history category.

### 🛑 Mastery Retention Speedbump
To keep preparation hyper-focused and prevent repetitive, low-impact study slots, the core includes a history scanner. If a user tries to log a micro-topic that has already successfully reached Level 3 mastery (`Read+Recall+Summary`), the tracker flashes an intentional warning gate asking if they truly want to re-record the session.

### 📊 Focused Module-Wise Dashboard Metrics
Instead of cluttering the user's field of view with massive overall syllabus metrics, the reporting module tracks the exact metadata touched *during that specific session*. Upon exiting, it aggregates data across both CSV files to calculate the user's precise completion ratio and percentage for only the targeted textbook modules.

---

## 🧪 Automated Test Execution Suite

Every internal component is guarded by comprehensive test implementations inside `test_project.py`:
* **`test_sanitize_topic_input`**: Validates structural string conversions, trailing space stripping, and spacing transformations.
* **`test_get_scheduled_subjects`**: Simulates routine calendar constraints, verifying timetable mapping and bounds checks for abnormal index ranges.
* **`test_verify_topic_exists`**: Tests real database input loops using mock system files to ensure accurate string extraction and handling of faulty entries.
* **`test_log_study_session`**: Verifies automated file writing integrity, correct header generation, and active catch gates for dirty input strings like alphabetical durations.
* **`test_check_mastery_completed`**: Simulates historical records to check that full mastery flags trigger correctly under case-blind evaluations.



