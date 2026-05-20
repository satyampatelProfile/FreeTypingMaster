import tkinter as tk
from tkinter import messagebox, ttk
import time
import winsound
from layouts import map_key
from widgets.virtual_keyboard import VirtualKeyboard
from database import log_test_result

class TypingArenaFrame(tk.Frame):
    def __init__(self, parent, test_name, text_content, layout_name="English", duration_mins=10, is_exam_mode=False, exam_rules=None, on_finish_callback=None, cand_name="Demo Candidate", cand_roll="99214051", username="Guest"):
        from settings import settings_manager
        theme = settings_manager.get("theme")
        if theme == "dark":
            self.bg_main = "#0f172a"
            self.bg_card = "#1e293b"
            self.fg_main = "#cbd5e1"
            self.accent_blue = "#38bdf8"
            self.bg_input = "#0f172a"
            self.fg_input = "#cbd5e1"
            self.settings_bg = "#1e293b"
            self.settings_fg = "#cbd5e1"
            self.guide_bg = "#1e3a5f"
            self.guide_fg = "#38bdf8"
        else:
            self.bg_main = "#f1f5f9"
            self.bg_card = "#ffffff"
            self.fg_main = "#0f172a"
            self.accent_blue = "#0f3d59"
            self.bg_input = "#f8fafc"
            self.fg_input = "#0f172a"
            self.settings_bg = "#1e293b"
            self.settings_fg = "white"
            self.guide_bg = "#dcfce7"
            self.guide_fg = "#15803d"
            
        super().__init__(parent, bg="#e2e8f0" if is_exam_mode else self.bg_main)
        
        self.test_name = test_name
        self.prompt_text = text_content.strip()
        self.prompt_words = self.prompt_text.split()
        self.layout_name = layout_name
        self.duration_seconds = duration_mins * 60
        self.is_exam_mode = is_exam_mode
        self.on_finish_callback = on_finish_callback
        self.cand_name_str = cand_name
        self.cand_roll_str = cand_roll
        self.username = username
        
        # Default settings
        self.highlight_enabled = True
        self.backspace_mode = "allowed"   # "allowed", "blocked", "count_only"
        self.scroll_mode = "auto"         # "auto" or "manual"
        self.error_sound_enabled = True
        self.show_keyboard_flag = True
        self.font_size = 16
        self.font_family = "Segoe UI"
        
        # Override settings for mock exams
        if is_exam_mode:
            self.highlight_enabled = False
            self.backspace_mode = "allowed"
            self.scroll_mode = "manual"
            self.show_keyboard_flag = False
            if exam_rules:
                self.highlight_enabled = exam_rules.get("highlight", False)
                self.backspace_mode = exam_rules.get("backspace", "allowed")
                self.scroll_mode = exam_rules.get("scroll", "manual")
            
        # Stats tracking
        self.timer_started = False
        self.start_time = None
        self.time_remaining = self.duration_seconds
        self.total_keystrokes = 0
        self.backspace_count = 0
        self.error_count = 0
        
        # Track word indices
        self.current_word_idx = 0
        self.word_ranges = []
        self.word_states = {} # idx -> "correct", "incorrect", "pending"
        self.typed_words_list = []
        
        # Build selected UI layout
        self.create_widgets()
        self.load_prompt_text()
        self.update_stats_display()
        self.update_timer_label()

    def create_widgets(self):
        if self.is_exam_mode:
            self.create_exam_widgets()
        else:
            self.create_practice_widgets()

    def create_practice_widgets(self):
        # 1. Top Panel: Stats
        self.top_bar = tk.Frame(self, bg=self.accent_blue, pady=8, padx=15)
        self.top_bar.pack(fill="x")
        
        self.timer_lbl = tk.Label(self.top_bar, text="Time: 00:00", font=("Segoe UI", 13, "bold"), fg="#64ffda" if self.accent_blue != "#38bdf8" else "#0f172a", bg=self.accent_blue)
        self.timer_lbl.pack(side="left", padx=10)
        
        self.wpm_lbl = tk.Label(self.top_bar, text="Net Speed: 0 WPM", font=("Segoe UI", 12, "bold"), fg="white" if self.accent_blue != "#38bdf8" else "#0f172a", bg=self.accent_blue)
        self.wpm_lbl.pack(side="left", padx=15)
        
        self.accuracy_lbl = tk.Label(self.top_bar, text="Accuracy: 100%", font=("Segoe UI", 12, "bold"), fg="white" if self.accent_blue != "#38bdf8" else "#0f172a", bg=self.accent_blue)
        self.accuracy_lbl.pack(side="left", padx=15)
        
        self.backspaces_lbl = tk.Label(self.top_bar, text="Backspaces: 0", font=("Segoe UI", 11), fg="#cbd5e1" if self.accent_blue != "#38bdf8" else "#1e293b", bg=self.accent_blue)
        self.backspaces_lbl.pack(side="left", padx=10)
        
        self.btn_reset = tk.Button(self.top_bar, text="Reset Practice 🔄", font=("Segoe UI", 9, "bold"), bg="#ef4444", fg="white", bd=0, padx=12, pady=4, cursor="hand2", command=self.reset_test)
        self.btn_reset.pack(side="right", padx=10)
        
        self.btn_submit = tk.Button(self.top_bar, text="Submit Test 🏁", font=("Segoe UI", 9, "bold"), bg="#10b981", fg="white", bd=0, padx=12, pady=4, cursor="hand2", command=self.finish_test)
        self.btn_submit.pack(side="right", padx=5)
        
        # 2. Settings Bar
        self.settings_bar = tk.Frame(self, bg=self.settings_bg, pady=6, padx=10)
        self.settings_bar.pack(fill="x")
        
        # Font family and sizes
        tk.Label(self.settings_bar, text="Font Family:", fg=self.settings_fg, bg=self.settings_bg, font=("Segoe UI", 9)).pack(side="left", padx=5)
        self.font_family_var = tk.StringVar(value=self.font_family)
        self.font_family_menu = ttk.Combobox(self.settings_bar, textvariable=self.font_family_var, values=["Segoe UI", "Arial", "Consolas", "Courier New", "Mangal"], width=12, state="readonly")
        self.font_family_menu.pack(side="left", padx=5)
        self.font_family_menu.bind("<<ComboboxSelected>>", self.change_font_family)
        
        tk.Label(self.settings_bar, text="Size:", fg=self.settings_fg, bg=self.settings_bg, font=("Segoe UI", 9)).pack(side="left", padx=(10, 2))
        tk.Button(self.settings_bar, text="A-", width=3, bg="#334155" if self.settings_bg == "#1e293b" else "#cbd5e1", fg="white" if self.settings_bg == "#1e293b" else "black", bd=0, cursor="hand2", command=self.decrease_font).pack(side="left", padx=2)
        tk.Button(self.settings_bar, text="A+", width=3, bg="#334155" if self.settings_bg == "#1e293b" else "#cbd5e1", fg="white" if self.settings_bg == "#1e293b" else "black", bd=0, cursor="hand2", command=self.increase_font).pack(side="left", padx=2)
        
        # Practice checkboxes
        self.kbd_var = tk.BooleanVar(value=self.show_keyboard_flag)
        tk.Checkbutton(self.settings_bar, text="Show Keyboard", variable=self.kbd_var, selectcolor=self.settings_bg, fg=self.settings_fg, bg=self.settings_bg, activeforeground="white", activebackground=self.settings_bg, font=("Segoe UI", 9), command=self.toggle_keyboard).pack(side="left", padx=12)
        
        self.hl_var = tk.BooleanVar(value=self.highlight_enabled)
        tk.Checkbutton(self.settings_bar, text="Highlight Words", variable=self.hl_var, selectcolor=self.settings_bg, fg=self.settings_fg, bg=self.settings_bg, activeforeground="white", activebackground=self.settings_bg, font=("Segoe UI", 9), command=self.toggle_highlight).pack(side="left", padx=12)
        
        self.scroll_var = tk.BooleanVar(value=self.scroll_mode == "auto")
        tk.Checkbutton(self.settings_bar, text="Auto-Scroll", variable=self.scroll_var, selectcolor=self.settings_bg, fg=self.settings_fg, bg=self.settings_bg, activeforeground="white", activebackground=self.settings_bg, font=("Segoe UI", 9), command=self.toggle_scroll).pack(side="left", padx=12)
        
        tk.Label(self.settings_bar, text="Backspace:", fg=self.settings_fg, bg=self.settings_bg, font=("Segoe UI", 9)).pack(side="left", padx=(10, 2))
        self.backspace_opt = tk.StringVar(value=self.backspace_mode)
        self.backspace_menu = tk.OptionMenu(self.settings_bar, self.backspace_opt, "allowed", "blocked", "count_only", command=self.change_backspace_policy)
        self.backspace_menu.config(bg="#334155" if self.settings_bg == "#1e293b" else "#cbd5e1", fg="white" if self.settings_bg == "#1e293b" else "black", bd=0, highlightthickness=0)
        self.backspace_menu["menu"].config(bg="#334155" if self.settings_bg == "#1e293b" else "#cbd5e1", fg="white" if self.settings_bg == "#1e293b" else "black")
        self.backspace_menu.pack(side="left", padx=5)

        # 3. Learning Finger Guide Bar
        self.guide_bar = tk.Frame(self, bg=self.guide_bg, pady=6)
        self.guide_bar.pack(fill="x")
        self.finger_lbl = tk.Label(self.guide_bar, text="Finger Position Guide: Place fingers on Home Row to begin practice.", font=("Segoe UI", 10, "bold"), fg=self.guide_fg, bg=self.guide_bg)
        self.finger_lbl.pack(anchor="center")

        # Keyboard Container (Packed first at bottom to reserve space)
        self.keyboard_container = tk.Frame(self, bg=self.bg_main, pady=2)
        self.keyboard_container.pack(fill="x", side="bottom")
        
        self.virtual_keyboard = VirtualKeyboard(self.keyboard_container, layout=self.layout_name, bg=self.bg_main)
        self.virtual_keyboard.update_font(self.font_family)
        self.virtual_keyboard.pack(fill="x", expand=True, padx=15)

        # 4. Text Boxes Panel (Packed after, expanding to fill remaining central space)
        self.text_panel = tk.Frame(self, bg=self.bg_main)
        self.text_panel.pack(fill="both", expand=True, padx=15, pady=5)
        
        # Prompt Pane
        self.top_frame = tk.LabelFrame(self.text_panel, text="Prompt Text", bg=self.bg_card, fg=self.accent_blue, font=("Segoe UI", 10, "bold"), padx=5, pady=5)
        self.top_frame.pack(fill="both", expand=True, pady=(0, 3))
        self.top_scrollbar = tk.Scrollbar(self.top_frame)
        self.top_scrollbar.pack(side="right", fill="y")
        
        self.top_text = tk.Text(self.top_frame, wrap="word", font=(self.font_family, self.font_size), height=3, spacing1=6, spacing2=6, spacing3=6, yscrollcommand=self.top_scrollbar.set, bg=self.bg_card, fg=self.fg_main, bd=0, cursor="arrow")
        self.top_text.pack(fill="both", expand=True)
        self.top_scrollbar.config(command=self.top_text.yview)
        
        # Highlighting tags
        from settings import settings_manager
        theme = settings_manager.get("theme")
        correct_color = "#10b981" if theme != "dark" else "#34d399"
        incorrect_color = "#ef4444" if theme != "dark" else "#f87171"
        
        self.top_text.tag_config("active", background="#fef08a" if theme != "dark" else "#854d0e", foreground="#000000" if theme != "dark" else "#ffffff") # Yellow / Dark Gold
        self.top_text.tag_config("correct", foreground=correct_color) # Emerald Green
        self.top_text.tag_config("incorrect", foreground=incorrect_color, underline=True) # Red
        self.top_text.bind("<Key>", lambda e: "break") # Read-only
        
        # Typing Pane
        self.bottom_frame = tk.LabelFrame(self.text_panel, text=f"Type Here (Keyboard Layout: {self.layout_name})", bg=self.bg_card, fg=self.accent_blue, font=("Segoe UI", 10, "bold"), padx=5, pady=5)
        self.bottom_frame.pack(fill="both", expand=True, pady=(3, 0))
        self.bottom_scrollbar = tk.Scrollbar(self.bottom_frame)
        self.bottom_scrollbar.pack(side="right", fill="y")
        
        self.bottom_text = tk.Text(self.bottom_frame, wrap="word", font=(self.font_family, self.font_size), height=3, spacing1=6, spacing2=6, spacing3=6, yscrollcommand=self.bottom_scrollbar.set, bg=self.bg_input, fg=self.fg_input, bd=0, undo=True)
        self.bottom_text.pack(fill="both", expand=True)
        self.bottom_scrollbar.config(command=self.bottom_text.yview)
        
        self.bottom_text.bind("<KeyPress>", self.on_key_press)
        self.bottom_text.bind("<KeyRelease>", self.on_key_release)
        self.bottom_text.focus_set()


    def create_exam_widgets(self):
        # 1. TCS iON Blue Top Banner
        self.exam_banner = tk.Frame(self, bg="#1e3a8a", pady=6, padx=15)
        self.exam_banner.pack(fill="x")
        
        tk.Label(self.exam_banner, text="CANDIDATE MOCK EXAM CONSOLE - ONLINE LAB MODE", font=("Segoe UI", 12, "bold"), fg="white", bg="#1e3a8a").pack(side="left")
        tk.Label(self.exam_banner, text="System: NODE_240", font=("Segoe UI", 10, "bold"), fg="#93c5fd", bg="#1e3a8a").pack(side="right")
        
        # Sub title banner
        self.exam_sub_banner = tk.Frame(self, bg="#f1f5f9", bd=1, relief="solid")
        self.exam_sub_banner.pack(fill="x")
        tk.Label(self.exam_sub_banner, text=f"Exam: {self.test_name}", font=("Segoe UI", 10, "bold"), fg="#1e293b", bg="#f1f5f9").pack(side="left", padx=15, pady=4)
        
        # Main split container
        self.exam_main_body = tk.Frame(self, bg="#e2e8f0")
        self.exam_main_body.pack(fill="both", expand=True)
        
        # Left Panel (Text fields)
        self.exam_left_pane = tk.Frame(self.exam_main_body, bg="#e2e8f0", padx=10, pady=10)
        self.exam_left_pane.pack(side="left", fill="both", expand=True)
        
        # Prompt box
        self.top_frame = tk.LabelFrame(self.exam_left_pane, text="Exam Question Prompt Passage (Scroll to read)", font=("Segoe UI", 9, "bold"), bg="white")
        self.top_frame.pack(fill="both", expand=True, pady=(0, 5))
        
        self.top_scrollbar = tk.Scrollbar(self.top_frame)
        self.top_scrollbar.pack(side="right", fill="y")
        
        self.top_text = tk.Text(self.top_frame, wrap="word", font=(self.font_family, self.font_size), height=8, spacing1=6, spacing2=6, spacing3=6, yscrollcommand=self.top_scrollbar.set, bg="white", fg="#1e293b", bd=0, cursor="arrow")
        self.top_text.pack(fill="both", expand=True)
        self.top_scrollbar.config(command=self.top_text.yview)
        self.top_text.bind("<Key>", lambda e: "break")
        
        # Text highlighting tags
        self.top_text.tag_config("active", background="#fef08a", foreground="#000000") # Yellow
        self.top_text.tag_config("correct", foreground="#10b981") # Emerald Green
        self.top_text.tag_config("incorrect", foreground="#ef4444", underline=True) # Red
        
        # Typing box
        self.bottom_frame = tk.LabelFrame(self.exam_left_pane, text="Enter Text in Textbox below", font=("Segoe UI", 9, "bold"), bg="white")
        self.bottom_frame.pack(fill="both", expand=True, pady=(5, 0))
        
        self.bottom_scrollbar = tk.Scrollbar(self.bottom_frame)
        self.bottom_scrollbar.pack(side="right", fill="y")
        
        self.bottom_text = tk.Text(self.bottom_frame, wrap="word", font=(self.font_family, self.font_size), height=8, spacing1=6, spacing2=6, spacing3=6, yscrollcommand=self.bottom_scrollbar.set, bg="#f8fafc", fg="#0f172a", bd=0)
        self.bottom_text.pack(fill="both", expand=True)
        self.bottom_scrollbar.config(command=self.bottom_text.yview)
        
        self.bottom_text.bind("<KeyPress>", self.on_key_press)
        self.bottom_text.bind("<KeyRelease>", self.on_key_release)
        self.bottom_text.focus_set()
        
        # Right Panel (Candidate card + Timer)
        self.exam_right_pane = tk.Frame(self.exam_main_body, bg="#f1f5f9", width=220, bd=1, relief="solid")
        self.exam_right_pane.pack(side="right", fill="y", padx=10, pady=10)
        self.exam_right_pane.pack_propagate(False)
        
        # Photo box
        self.photo_frame = tk.Frame(self.exam_right_pane, bg="white", bd=1, relief="solid", width=120, height=120)
        self.photo_frame.pack(pady=15)
        self.photo_frame.pack_propagate(False)
        
        self.photo_lbl = tk.Label(self.photo_frame, text="👤", font=("Segoe UI", 64), bg="white", fg="#94a3b8")
        self.photo_lbl.pack(fill="both", expand=True)
        
        # Details
        self.cand_name = tk.Label(self.exam_right_pane, text=self.cand_name_str, font=("Segoe UI", 11, "bold"), fg="#1e293b", bg="#f1f5f9")
        self.cand_name.pack()
        
        self.cand_roll = tk.Label(self.exam_right_pane, text=f"Roll No: {self.cand_roll_str}", font=("Segoe UI", 9), fg="#64748b", bg="#f1f5f9")
        self.cand_roll.pack(pady=2)
        
        self.cand_layout = tk.Label(self.exam_right_pane, text=f"Layout: {self.layout_name}", font=("Segoe UI", 9, "italic"), fg="#64748b", bg="#f1f5f9")
        self.cand_layout.pack()
        
        # Timer box
        self.timer_container = tk.Frame(self.exam_right_pane, bg="#fee2e2", bd=1, relief="solid")
        self.timer_container.pack(fill="x", padx=10, pady=20)
        
        tk.Label(self.timer_container, text="Remaining Time", font=("Segoe UI", 8, "bold"), fg="#991b1b", bg="#fee2e2").pack(pady=(5, 0))
        self.timer_lbl = tk.Label(self.timer_container, text="15:00", font=("Segoe UI", 16, "bold"), fg="#ef4444", bg="#fee2e2")
        self.timer_lbl.pack(pady=(0, 5))
        
        # Create hidden stats labels to prevent errors in update_stats_display
        self.wpm_lbl = tk.Label(self)
        self.accuracy_lbl = tk.Label(self)
        self.backspaces_lbl = tk.Label(self)
        
        # Dummy virtual keyboard for key events, placed in a hidden layout structure
        self.keyboard_container = tk.Frame(self)
        self.virtual_keyboard = VirtualKeyboard(self.keyboard_container, layout=self.layout_name)
        
        # Footer "Submit Exam" button
        self.exam_footer = tk.Frame(self, bg="#e2e8f0", pady=8, padx=15, bd=1, relief="solid")
        self.exam_footer.pack(fill="x", side="bottom")
        
        tk.Label(self.exam_footer, text="Note: Exam will auto-submit when the timer reaches 00:00.", font=("Segoe UI", 9, "italic"), fg="#475569", bg="#e2e8f0").pack(side="left")
        
        self.btn_submit = tk.Button(self.exam_footer, text="Submit Exam 🏁", font=("Segoe UI", 10, "bold"), bg="#15803d", fg="white", bd=0, padx=20, pady=6, cursor="hand2", command=self.finish_test)
        self.btn_submit.pack(side="right")

    def change_font_family(self, event=None):
        self.font_family = self.font_family_var.get()
        self.top_text.config(font=(self.font_family, self.font_size))
        self.bottom_text.config(font=(self.font_family, self.font_size))
        if hasattr(self, "virtual_keyboard") and self.virtual_keyboard:
            self.virtual_keyboard.update_font(self.font_family)

    def load_prompt_text(self):
        self.top_text.config(state="normal")
        self.top_text.delete("1.0", "end")
        self.word_ranges = []
        
        # Load word by word and capture start/end positions
        for i, word in enumerate(self.prompt_words):
            start_index = self.top_text.index("insert")
            self.top_text.insert("insert", word)
            end_index = self.top_text.index("insert")
            self.top_text.insert("insert", " ")
            self.word_ranges.append((start_index, end_index))
            self.word_states[i] = "pending"
            
        self.top_text.config(state="disabled")
        self.highlight_word()

    def highlight_word(self):
        # Clear previous highlights
        self.top_text.tag_remove("active", "1.0", "end")
        
        if not self.highlight_enabled:
            return
            
        if self.current_word_idx < len(self.word_ranges):
            start, end = self.word_ranges[self.current_word_idx]
            self.top_text.tag_add("active", start, end)
            
            # Scroll to active word
            if self.scroll_mode == "auto":
                self.top_text.see(start)
                
            # Update virtual keyboard highlight and posture guide
            active_word = self.prompt_words[self.current_word_idx]
            typed_current_word = self.get_current_typed_word()
            target_char = ""
            if len(typed_current_word) < len(active_word):
                target_char = active_word[len(typed_current_word)]
            else:
                target_char = " " # Expect space
                
            finger_name = self.virtual_keyboard.highlight_next_key(target_char)
            
            if hasattr(self, "finger_lbl"):
                display_char = target_char
                if target_char == " ":
                    display_char = "Spacebar"
                self.finger_lbl.config(text=f"Target Key: [ {display_char} ]   ➔   Use: {finger_name}")

    def get_current_typed_word(self):
        typed_text = self.bottom_text.get("1.0", "end - 1 chars")
        typed_words = typed_text.split()
        if not typed_words:
            return ""
        if typed_text and typed_text[-1] == " ":
            return ""
        return typed_words[-1]

    def on_key_press(self, event):
        if self.time_remaining <= 0:
            return "break"
            
        if not self.timer_started:
            self.timer_started = True
            self.start_time = time.time()
            self.tick_timer()
            
        char = event.char
        key = event.keysym
        
        if key == "BackSpace":
            self.backspace_count += 1
            self.backspaces_lbl.config(text=f"Backspaces: {self.backspace_count}")
            
            if self.backspace_mode == "blocked":
                return "break"
            elif self.backspace_mode == "count_only":
                typed_text = self.bottom_text.get("1.0", "end - 1 chars")
                if typed_text and typed_text[-1] == " ":
                    return "break"
                    
        # Animate keypress
        self.virtual_keyboard.animate_key_press(char if char else key)
        
        # Remington/Inscript/Krutidev transliterations
        if self.layout_name != "English" and len(char) == 1 and char.isprintable():
            trans_char = map_key(char, self.layout_name)
            self.bottom_text.insert("insert", trans_char)
            self.total_keystrokes += 1
            self.check_char_accuracy(trans_char)
            return "break"
            
        elif len(char) == 1 and char.isprintable():
            self.total_keystrokes += 1
            self.check_char_accuracy(char)

    def check_char_accuracy(self, typed_char):
        pass

    def on_key_release(self, event):
        self.evaluate_typing_progress()

    def evaluate_typing_progress(self):
        typed_text = self.bottom_text.get("1.0", "end - 1 chars")
        typed_words = typed_text.split()
        
        words_count = len(typed_words)
        ends_with_space = typed_text.endswith(" ")
        
        # Check if user has finished typing all prompt words
        if words_count >= len(self.prompt_words) and words_count > 0:
            last_word_typed = typed_words[-1]
            last_word_expected = self.prompt_words[-1]
            if ends_with_space or len(last_word_typed) >= len(last_word_expected):
                # Trigger final assessment of any pending words
                for idx in range(len(self.prompt_words)):
                    if self.word_states.get(idx, "pending") == "pending":
                        expected = self.prompt_words[idx]
                        typed = typed_words[idx] if idx < len(typed_words) else ""
                        self.top_text.config(state="normal")
                        start, end = self.word_ranges[idx]
                        if expected == typed:
                            self.word_states[idx] = "correct"
                            self.top_text.tag_remove("active", start, end)
                            self.top_text.tag_add("correct", start, end)
                        else:
                            self.word_states[idx] = "incorrect"
                            self.error_count += 1
                            self.top_text.tag_remove("active", start, end)
                            self.top_text.tag_add("incorrect", start, end)
                            if self.error_sound_enabled:
                                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                        self.top_text.config(state="disabled")
                self.finish_test()
                return

        new_idx = words_count
        if not ends_with_space and words_count > 0:
            new_idx = words_count - 1
            
        if new_idx != self.current_word_idx:
            for idx in range(min(new_idx, len(self.prompt_words))):
                if self.word_states[idx] == "pending":
                    expected = self.prompt_words[idx]
                    typed = typed_words[idx] if idx < len(typed_words) else ""
                    
                    self.top_text.config(state="normal")
                    start, end = self.word_ranges[idx]
                    if expected == typed:
                        self.word_states[idx] = "correct"
                        self.top_text.tag_remove("active", start, end)
                        self.top_text.tag_add("correct", start, end)
                    else:
                        self.word_states[idx] = "incorrect"
                        self.error_count += 1
                        self.top_text.tag_remove("active", start, end)
                        self.top_text.tag_add("incorrect", start, end)
                        if self.error_sound_enabled:
                            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                    self.top_text.config(state="disabled")
            
            if new_idx < self.current_word_idx:
                for idx in range(new_idx, self.current_word_idx):
                    self.top_text.config(state="normal")
                    start, end = self.word_ranges[idx]
                    self.top_text.tag_remove("correct", start, end)
                    self.top_text.tag_remove("incorrect", start, end)
                    if self.word_states[idx] == "incorrect":
                        self.error_count = max(0, self.error_count - 1)
                    self.word_states[idx] = "pending"
                    self.top_text.config(state="disabled")
                    
            self.current_word_idx = new_idx
            
        self.highlight_word()
        self.update_stats_display()

    def update_stats_display(self):
        elapsed_mins = (self.duration_seconds - self.time_remaining) / 60.0
        if elapsed_mins <= 0:
            if self.timer_started and self.start_time:
                elapsed_mins = (time.time() - self.start_time) / 60.0
            else:
                elapsed_mins = 0.001
                
        typed_text = self.bottom_text.get("1.0", "end - 1 chars")
        typed_words = typed_text.split()
        total_typed_words = len(typed_words)
        
        # Calculate correct keystrokes matching government exam standard
        # (Only correctly typed words count towards correct keystrokes; gibberish / error words count as 0)
        correct_keystrokes = 0
        for idx in range(min(total_typed_words, len(self.prompt_words))):
            if idx == self.current_word_idx:
                expected_word = self.prompt_words[idx]
                typed_word = typed_words[idx] if idx < len(typed_words) else ""
                if typed_word and expected_word.startswith(typed_word):
                    correct_keystrokes += len(typed_word)
            else:
                if self.word_states.get(idx) == "correct":
                    correct_keystrokes += len(self.prompt_words[idx]) + 1
                    
        gross_wpm = (self.total_keystrokes / 5.0) / elapsed_mins
        net_wpm = (correct_keystrokes / 5.0) / elapsed_mins
        if net_wpm < 0:
            net_wpm = 0.0
            
        accuracy = 100.0
        if total_typed_words > 0:
            correct_cnt = sum(1 for idx in range(total_typed_words) if idx < len(self.prompt_words) and self.word_states[idx] == "correct")
            if self.current_word_idx < len(self.prompt_words) and self.current_word_idx < len(typed_words):
                curr_expected = self.prompt_words[self.current_word_idx]
                curr_typed = typed_words[self.current_word_idx]
                if curr_typed and curr_expected.startswith(curr_typed):
                    correct_cnt += 1
            accuracy = (correct_cnt / max(1, total_typed_words)) * 100.0
            if accuracy > 100.0:
                accuracy = 100.0
                
        self.wpm_lbl.config(text=f"Net Speed: {round(net_wpm)} WPM")
        self.accuracy_lbl.config(text=f"Accuracy: {round(accuracy, 1)}%")
        
        return {
            "gross_wpm": round(gross_wpm, 1),
            "net_wpm": round(net_wpm, 1),
            "accuracy": round(accuracy, 1),
            "errors": self.error_count,
            "backspaces": self.backspace_count,
            "strokes": self.total_keystrokes
        }

    def tick_timer(self):
        if not self.timer_started or self.time_remaining <= 0:
            return
            
        elapsed = time.time() - self.start_time
        self.time_remaining = max(0, int(self.duration_seconds - elapsed))
        
        self.update_timer_label()
        
        if self.time_remaining <= 0:
            self.finish_test()
        else:
            self.after(1000, self.tick_timer)

    def update_timer_label(self):
        mins, secs = divmod(self.time_remaining, 60)
        self.timer_lbl.config(text=f"{mins:02d}:{secs:02d}" if self.is_exam_mode else f"Time: {mins:02d}:{secs:02d}")
        
        if self.time_remaining <= 30:
            self.timer_lbl.config(fg="#991b1b" if self.is_exam_mode else "#ef4444")
        else:
            self.timer_lbl.config(fg="#991b1b" if self.is_exam_mode else ("#0f172a" if self.accent_blue == "#38bdf8" else "#64ffda"))

    def finish_test(self):
        self.timer_started = False
        
        self.top_text.config(state="normal")
        self.top_text.tag_remove("active", "1.0", "end")
        self.top_text.config(state="disabled")
        
        stats = self.update_stats_display()
        elapsed_time = self.duration_seconds - self.time_remaining
        
        log_test_result(
            self.username,
            self.test_name,
            "English" if self.layout_name == "English" else "Hindi",
            self.layout_name,
            self.duration_seconds,
            elapsed_time,
            stats["gross_wpm"],
            stats["net_wpm"],
            stats["accuracy"],
            stats["backspaces"],
            stats["errors"],
            stats["strokes"]
        )
        
        msg = f"Test Complete!\n\nNet Speed: {stats['net_wpm']} WPM\nAccuracy: {stats['accuracy']}%\nErrors: {stats['errors']}\nBackspaces: {stats['backspaces']}"
        messagebox.showinfo("Result Summary", msg)
        
        if self.on_finish_callback:
            result_data = {
                "test_name": self.test_name,
                "layout": self.layout_name,
                "duration": self.duration_seconds,
                "elapsed": elapsed_time,
                "gross_wpm": stats["gross_wpm"],
                "net_wpm": stats["net_wpm"],
                "accuracy": stats["accuracy"],
                "backspaces": stats["backspaces"],
                "errors": stats["errors"],
                "strokes": stats["strokes"],
                "prompt_words": self.prompt_words,
                "typed_words": self.bottom_text.get("1.0", "end - 1 chars").split(),
                "word_states": self.word_states
            }
            self.on_finish_callback(result_data)

    def reset_test(self):
        self.timer_started = False
        self.start_time = None
        self.time_remaining = self.duration_seconds
        self.total_keystrokes = 0
        self.backspace_count = 0
        self.error_count = 0
        self.current_word_idx = 0
        
        self.bottom_text.delete("1.0", "end")
        self.load_prompt_text()
        self.update_stats_display()
        self.update_timer_label()
        self.backspaces_lbl.config(text="Backspaces: 0")
        self.bottom_text.focus_set()

    def increase_font(self):
        if self.font_size < 28:
            self.font_size += 2
            self.top_text.config(font=(self.font_family, self.font_size))
            self.bottom_text.config(font=(self.font_family, self.font_size))

    def decrease_font(self):
        if self.font_size > 12:
            self.font_size -= 2
            self.top_text.config(font=(self.font_family, self.font_size))
            self.bottom_text.config(font=(self.font_family, self.font_size))

    def toggle_keyboard(self):
        self.show_keyboard_flag = self.kbd_var.get()
        if self.show_keyboard_flag:
            self.text_panel.pack_forget()
            self.keyboard_container.pack(fill="x", side="bottom")
            self.text_panel.pack(fill="both", expand=True, padx=15, pady=10)
        else:
            self.keyboard_container.pack_forget()

    def toggle_highlight(self):
        self.highlight_enabled = self.hl_var.get()
        self.highlight_word()

    def toggle_scroll(self):
        self.scroll_mode = "auto" if self.scroll_var.get() else "manual"
        self.highlight_word()

    def change_backspace_policy(self, val):
        self.backspace_mode = val
        self.bottom_text.focus_set()
