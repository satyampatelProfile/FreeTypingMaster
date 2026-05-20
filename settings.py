import os
import json
import sys

if getattr(sys, 'frozen', False):
    SETTINGS_FILE = os.path.join(os.path.dirname(sys.executable), "settings_config.json")
else:
    SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings_config.json")

DEFAULT_SETTINGS = {
    "theme": "light",              # "light" or "dark"
    "font_size": 16,               # 12 to 28
    "highlight_enabled": True,     # True or False
    "backspace_mode": "allowed",   # "allowed", "blocked", "count_only"
    "scroll_mode": "auto",         # "auto" or "manual"
    "error_sound_enabled": True,   # True or False
    "layout": "English",           # "English", "Hindi (Remington GAIL)", "Hindi (Inscript)", "Hindi (Krutidev)"
    "duration": 10,                # minutes: 1, 2, 5, 10, 15, 20
    "show_keyboard": True,         # True or False
    "drive_backup_paths": {}       # maps username/email to local folder path
}

class SettingsManager:
    def __init__(self):
        self.settings = DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    data = json.load(f)
                    for key in self.settings:
                        if key in data:
                            self.settings[key] = data[key]
            except Exception as e:
                print(f"Error loading settings: {e}")

    def save(self):
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def get(self, key):
        return self.settings.get(key, DEFAULT_SETTINGS.get(key))

    def set(self, key, value):
        if key in self.settings:
            self.settings[key] = value
            self.save()

# Global settings instance
settings_manager = SettingsManager()
