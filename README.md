# FreeTypingMaster ⌨️

A premium, modern desktop typing tutor built in Python and Tkinter designed for Hindi & English typing practice, government exam preparation (e.g., UPSSSC, SSC), and local multi-user profile tracking. It is 100% offline-first, requiring no internet connectivity—making it ideal for school labs and remote systems.

## Key Features

- **Hindi & English Support:** Full typing lessons and speed tests. Supports multiple Hindi keyboard layouts (Mangal Inscript, Remington GAIL).
- **Exam Arenas:** Practice standard typing mock exams with exact timers, evaluation formulas, and customizable criteria (highlight options, backspace behaviors, auto/manual scroll).
- **Staging & Numeric Keypad Mode:** Practice numerical keypad layouts with custom statistics.
- **Local Student Profiles Center:** Create custom profile accounts locally to track progress, words-per-minute (WPM), accuracy, and history across multiple sessions.
- **Interactive Visual Keyboard:** Real-time keypress visualization showing correct finger placements.
- **No Internet Required:** Zero network requests, local SQLite storage, and local settings manager.

## How to Run

### Option 1: Standalone Executable (For Windows Users)
For users who do not want to install Python, a pre-compiled Windows executable is available:
1. Navigate to the [Releases](https://github.com/satyampatelProfile/FreeTypingMaster/releases) section of this GitHub repository.
2. Download the latest `FreeTypingMaster.exe` file.
3. Double-click the file to run it. No installation is required.
   *(Note: The settings configuration and database records will be created and saved in the same directory where the executable is located.)*

### Option 2: Run from Source Code (For Developers)
1. Install Python 3.10 or newer on your system.
2. Clone this repository or download the ZIP source code.
3. Run the application from the project root:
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
