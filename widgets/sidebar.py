import tkinter as tk
from tkinter import ttk

class SidebarFrame(tk.Frame):
    def __init__(self, parent, active_callback, current_view="dashboard", current_user="Guest", is_online=False):
        self.active_callback = active_callback
        self.current_view = current_view
        self.mode = "all"
        self.buttons = {}
        self.current_user = current_user
        self.is_online = is_online
        
        super().__init__(parent, width=220)
        self.pack_propagate(False)
        self.update_theme_colors()

    def update_theme_colors(self):
        from settings import settings_manager
        theme = settings_manager.get("theme")
        if theme == "dark":
            self.bg_color = "#0f172a"      # Deep slate dark
            self.fg_color = "#cbd5e1"      # Softer light grey text
            self.hover_color = "#1e293b"   # Slate 800
            self.active_color = "#38bdf8"  # Neon blue accent
            self.active_text = "#0f172a"   # Dark text on active
        else:
            self.bg_color = "#0a192f"      # Dark Deep Navy
            self.fg_color = "#e2e8f0"      # Light grey
            self.hover_color = "#172a45"   # Medium Navy
            self.active_color = "#00b4d8"  # Cyan accent
            self.active_text = "#0a192f"   # Text color for active item
            
        self.config(bg=self.bg_color)
        self.build_sidebar()

    def build_sidebar(self):
        # Clear existing widgets
        for child in self.winfo_children():
            child.destroy()
            
        # Heading
        self.header_frame = tk.Frame(self, bg=self.bg_color, pady=20)
        self.header_frame.pack(fill="x")
        
        self.title_label = tk.Label(
            self.header_frame, 
            text="OPENSOURCE", 
            font=("Segoe UI", 16, "bold"), 
            fg="#00b4d8", 
            bg=self.bg_color
        )
        self.title_label.pack()
        
        self.subtitle_label = tk.Label(
            self.header_frame, 
            text="TYPING TUTOR", 
            font=("Segoe UI", 9, "bold"), 
            fg="#64ffda", 
            bg=self.bg_color
        )
        self.subtitle_label.pack()
        
        # Divider line
        self.divider = tk.Frame(self, height=2, bg="#172a45")
        self.divider.pack(fill="x", padx=15, pady=5)
        
        # User Profile Frame
        self.user_frame = tk.Frame(self, bg=self.bg_color, pady=10)
        self.user_frame.pack(fill="x", padx=15)
        
        # User details layout
        self.user_avatar = tk.Label(self.user_frame, text="👤", font=("Segoe UI", 18), bg=self.bg_color, fg=self.active_color)
        self.user_avatar.pack(side="left", padx=(0, 10))
        
        self.user_info_subframe = tk.Frame(self.user_frame, bg=self.bg_color)
        self.user_info_subframe.pack(side="left", fill="both", expand=True)
        
        # Determine username display and cloud/local badge
        self.user_name_lbl = tk.Label(
            self.user_info_subframe, 
            text=getattr(self, "current_user", "Guest"), 
            font=("Segoe UI", 10, "bold"), 
            fg=self.fg_color, 
            bg=self.bg_color,
            anchor="w"
        )
        self.user_name_lbl.pack(anchor="w")
        
        badge_text = "Local Profile 🖥️"
        badge_fg = "#94a3b8"
        self.user_badge_lbl = tk.Label(
            self.user_info_subframe, 
            text=badge_text, 
            font=("Segoe UI", 8), 
            fg=badge_fg, 
            bg=self.bg_color,
            anchor="w"
        )
        self.user_badge_lbl.pack(anchor="w")
        
        # Switch User Link
        self.switch_lnk = tk.Label(
            self.user_info_subframe,
            text="Switch Profile ➔",
            font=("Segoe UI", 8, "underline"),
            fg=self.active_color,
            bg=self.bg_color,
            cursor="hand2"
        )
        self.switch_lnk.pack(anchor="w", pady=(2, 0))
        self.switch_lnk.bind("<Button-1>", lambda e: self.select_view("user_management"))
        
        # Navigation Items list based on active mode
        if self.mode == "english":
            self.nav_items = [
                ("dashboard", "🏠  Back to Home"),
                ("english_typing", "🔤  English Tutor"),
                ("custom_test", "📝  Custom Practice"),
                ("history", "📊  Performance Logs"),
                ("settings", "⚙️  Settings")
            ]
        elif self.mode == "hindi":
            self.nav_items = [
                ("dashboard", "🏠  Back to Home"),
                ("hindi_typing", "🕉️  Hindi Tutor"),
                ("custom_test", "📝  Custom Practice"),
                ("history", "📊  Performance Logs"),
                ("settings", "⚙️  Settings")
            ]
        elif self.mode == "exam":
            self.nav_items = [
                ("dashboard", "🏠  Back to Home"),
                ("mock_exams", "🏆  Mock Exam Arena"),
                ("history", "📊  Performance Logs"),
                ("settings", "⚙️  Settings")
            ]
        else:
            self.nav_items = [
                ("dashboard", "🏠  Back to Home"),
                ("english_typing", "🔤  English Tutor"),
                ("hindi_typing", "🕉️  Hindi Tutor"),
                ("numeric_typing", "🔢  Numeric Tutor"),
                ("mock_exams", "🏆  Government Exams"),
                ("custom_test", "📝  Custom Practice"),
                ("history", "📊  Performance Logs"),
                ("settings", "⚙️  Settings")
            ]
            
        self.buttons = {}
        self.create_nav_buttons()
        
        # Footer (packed last so it stays at the bottom)
        self.footer_frame = tk.Frame(self, bg=self.bg_color, pady=15)
        self.footer_frame.pack(side="bottom", fill="x")
        
        self.footer_div = tk.Frame(self.footer_frame, height=1, bg="#172a45")
        self.footer_div.pack(fill="x", padx=15, pady=5)
        
        self.license_lbl = tk.Label(
            self.footer_frame, 
            text="License: Lifetime Active ✔", 
            font=("Segoe UI", 9, "italic"), 
            fg="#64ffda", 
            bg=self.bg_color
        )
        self.license_lbl.pack()
        
        self.version_lbl = tk.Label(
            self.footer_frame, 
            text="Version 4.2.1-Standard", 
            font=("Segoe UI", 8), 
            fg="#8892b0", 
            bg=self.bg_color
        )
        self.version_lbl.pack(pady=2)

    def create_nav_buttons(self):
        for view_id, label_text in self.nav_items:
            btn_frame = tk.Frame(self, bg=self.bg_color, pady=2)
            btn_frame.pack(fill="x", padx=10)
            
            btn = tk.Label(
                btn_frame, 
                text=label_text, 
                font=("Segoe UI", 11, "normal"),
                fg=self.fg_color,
                bg=self.bg_color,
                anchor="w",
                padx=15,
                pady=8,
                cursor="hand2"
            )
            btn.pack(fill="x")
            
            btn.bind("<Enter>", lambda e, b=btn, vid=view_id: self.on_hover(b, vid))
            btn.bind("<Leave>", lambda e, b=btn, vid=view_id: self.on_leave(b, vid))
            btn.bind("<Button-1>", lambda e, vid=view_id: self.select_view(vid))
            
            self.buttons[view_id] = btn
            
        self.update_active_visuals()

    def on_hover(self, btn, view_id):
        if view_id != self.current_view:
            btn.config(bg=self.hover_color, fg="#ffffff")

    def on_leave(self, btn, view_id):
        if view_id != self.current_view:
            btn.config(bg=self.bg_color, fg=self.fg_color)

    def select_view(self, view_id):
        self.current_view = view_id
        self.update_active_visuals()
        self.active_callback(view_id)

    def update_active_visuals(self):
        for view_id, btn in self.buttons.items():
            if view_id == self.current_view:
                btn.config(
                    bg=self.active_color, 
                    fg=self.active_text, 
                    font=("Segoe UI", 11, "bold")
                )
            else:
                if view_id in self.buttons:
                    btn.config(
                        bg=self.bg_color, 
                        fg=self.fg_color, 
                        font=("Segoe UI", 11, "normal")
                    )

    def set_mode(self, mode):
        if self.mode != mode:
            self.mode = mode
            self.build_sidebar()

    def update_user_profile(self, username, is_online):
        self.current_user = username
        self.is_online = is_online
        if hasattr(self, "user_name_lbl") and self.user_name_lbl:
            self.user_name_lbl.config(text=username)
        if hasattr(self, "user_badge_lbl") and self.user_badge_lbl:
            badge_text = "Local Profile 🖥️"
            badge_fg = "#94a3b8"
            self.user_badge_lbl.config(text=badge_text, fg=badge_fg)
