# OpenSource Typing Tutor ⌨️

A premium, modern desktop typing tutor built in Python and Tkinter designed for Hindi & English typing practice, government exam preparation (e.g., UPSSSC, SSC), and local multi-user profile tracking. It is 100% offline-first, requiring no internet connectivity—making it ideal for school labs and remote systems.

## Key Features

- **Hindi & English Support:** Full typing lessons and speed tests. Supports multiple Hindi keyboard layouts (Mangal Inscript, Remington GAIL).
- **Exam Arenas:** Practice standard typing mock exams with exact timers, evaluation formulas, and customizable criteria (highlight options, backspace behaviors, auto/manual scroll).
- **Staging & Numeric Keypad Mode:** Practice numerical keypad layouts with custom statistics.
- **Local Student Profiles Center:** Create custom profile accounts locally to track progress, words-per-minute (WPM), accuracy, and history across multiple sessions.
- **Interactive Visual Keyboard:** Real-time keypress visualization showing correct finger placements.
- **No Internet Required:** Zero network requests, local SQLite storage, and local settings manager.

## How to Run

### Option 1: Standalone Executable (For Normal Users)
Normal users can directly double-click and run the compiled Windows binary:
1. Locate the standalone executable inside the `dist/` directory:
   `dist/OpenSourceTypingTutor.exe`
2. Run it. No installation or Python setup is required. All settings and database records will be saved in the same directory as the executable.

### Option 2: Run from Source Code (For Developers)
1. Install Python 3.10 or newer.
2. Clone the repository and navigate to the project directory.
3. Run:
   ```bash
   python app.py
   ```

## Repository Structure

- `app.py`: Main entry point, router, and page views.
- `database.py`: Local SQLite database manager for history tracking.
- `settings.py`: JSON settings manager.
- `lessons.py`: English and Hindi typing course materials.
- `layouts.py`: Layout mappings and keyboard geometries.
- `widgets/`: Custom Tkinter UI components (Virtual Keyboard, Typing Arena, Sidebar).
- `verify.py`: Validation script for checking components.
