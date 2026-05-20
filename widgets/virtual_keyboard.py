import tkinter as tk
from layouts import REMINGTON_GAIL, INSCRIPT, KRUTIDEV

# Finger colors (pastel palette for premium aesthetics)
COLOR_LEFT_PINKY = "#ffccd5"
COLOR_LEFT_RING = "#ffe5d9"
COLOR_LEFT_MIDDLE = "#ffd7ba"
COLOR_LEFT_INDEX = "#d8f3dc"
COLOR_RIGHT_INDEX = "#e0f2fe"
COLOR_RIGHT_MIDDLE = "#e0f7fa"
COLOR_RIGHT_RING = "#f3e8ff"
COLOR_RIGHT_PINKY = "#fae8ff"
COLOR_THUMB = "#f1f5f9"

COLOR_HIGHLIGHT = "#facc15" # Vibrant Yellow for next key
COLOR_PRESSED = "#4ade80"   # Light Green for correctly pressed key

# Define key mapping to finger colors
KEY_FINGERS = {
    # Left Pinky
    "`": COLOR_LEFT_PINKY, "~": COLOR_LEFT_PINKY, "1": COLOR_LEFT_PINKY, "!": COLOR_LEFT_PINKY,
    "q": COLOR_LEFT_PINKY, "Q": COLOR_LEFT_PINKY, "a": COLOR_LEFT_PINKY, "A": COLOR_LEFT_PINKY,
    "z": COLOR_LEFT_PINKY, "Z": COLOR_LEFT_PINKY, "Tab": COLOR_LEFT_PINKY, "Caps": COLOR_LEFT_PINKY,
    "LShift": COLOR_LEFT_PINKY, "Ctrl": COLOR_LEFT_PINKY,
    # Left Ring
    "2": COLOR_LEFT_RING, "@": COLOR_LEFT_RING, "w": COLOR_LEFT_RING, "W": COLOR_LEFT_RING,
    "s": COLOR_LEFT_RING, "S": COLOR_LEFT_RING, "x": COLOR_LEFT_RING, "X": COLOR_LEFT_RING,
    # Left Middle
    "3": COLOR_LEFT_MIDDLE, "#": COLOR_LEFT_MIDDLE, "e": COLOR_LEFT_MIDDLE, "E": COLOR_LEFT_MIDDLE,
    "d": COLOR_LEFT_MIDDLE, "D": COLOR_LEFT_MIDDLE, "c": COLOR_LEFT_MIDDLE, "C": COLOR_LEFT_MIDDLE,
    # Left Index
    "4": COLOR_LEFT_INDEX, "$": COLOR_LEFT_INDEX, "5": COLOR_LEFT_INDEX, "%": COLOR_LEFT_INDEX,
    "r": COLOR_LEFT_INDEX, "R": COLOR_LEFT_INDEX, "t": COLOR_LEFT_INDEX, "T": COLOR_LEFT_INDEX,
    "f": COLOR_LEFT_INDEX, "F": COLOR_LEFT_INDEX, "g": COLOR_LEFT_INDEX, "G": COLOR_LEFT_INDEX,
    "v": COLOR_LEFT_INDEX, "V": COLOR_LEFT_INDEX, "b": COLOR_LEFT_INDEX, "B": COLOR_LEFT_INDEX,
    # Space / Thumbs
    "Space": COLOR_THUMB, "Alt": COLOR_THUMB, "Win": COLOR_THUMB,
    # Right Index
    "6": COLOR_RIGHT_INDEX, "^": COLOR_RIGHT_INDEX, "7": COLOR_RIGHT_INDEX, "&": COLOR_RIGHT_INDEX,
    "y": COLOR_RIGHT_INDEX, "Y": COLOR_RIGHT_INDEX, "u": COLOR_RIGHT_INDEX, "U": COLOR_RIGHT_INDEX,
    "h": COLOR_RIGHT_INDEX, "H": COLOR_RIGHT_INDEX, "j": COLOR_RIGHT_INDEX, "J": COLOR_RIGHT_INDEX,
    "n": COLOR_RIGHT_INDEX, "N": COLOR_RIGHT_INDEX, "m": COLOR_RIGHT_INDEX, "M": COLOR_RIGHT_INDEX,
    # Right Middle
    "8": COLOR_RIGHT_MIDDLE, "*": COLOR_RIGHT_MIDDLE, "i": COLOR_RIGHT_MIDDLE, "I": COLOR_RIGHT_MIDDLE,
    "k": COLOR_RIGHT_MIDDLE, "K": COLOR_RIGHT_MIDDLE, ",": COLOR_RIGHT_MIDDLE, "<": COLOR_RIGHT_MIDDLE,
    # Right Ring
    "9": COLOR_RIGHT_RING, "(": COLOR_RIGHT_RING, "o": COLOR_RIGHT_RING, "O": COLOR_RIGHT_RING,
    "l": COLOR_RIGHT_RING, "L": COLOR_RIGHT_RING, ".": COLOR_RIGHT_RING, ">": COLOR_RIGHT_RING,
    # Right Pinky
    "0": COLOR_RIGHT_PINKY, ")": COLOR_RIGHT_PINKY, "-": COLOR_RIGHT_PINKY, "_": COLOR_RIGHT_PINKY,
    "=": COLOR_RIGHT_PINKY, "+": COLOR_RIGHT_PINKY, "Backspace": COLOR_RIGHT_PINKY, "p": COLOR_RIGHT_PINKY,
    "P": COLOR_RIGHT_PINKY, "[": COLOR_RIGHT_PINKY, "{": COLOR_RIGHT_PINKY, "]": COLOR_RIGHT_PINKY,
    "}": COLOR_RIGHT_PINKY, "\\": COLOR_RIGHT_PINKY, "|": COLOR_RIGHT_PINKY, ";": COLOR_RIGHT_PINKY,
    ":": COLOR_RIGHT_PINKY, "'": COLOR_RIGHT_PINKY, '"': COLOR_RIGHT_PINKY, "Enter": COLOR_RIGHT_PINKY,
    "/": COLOR_RIGHT_PINKY, "?": COLOR_RIGHT_PINKY, "RShift": COLOR_RIGHT_PINKY
}

KEY_ROWS = [
    # Row 1
    [("`", "~"), ("1", "!"), ("2", "@"), ("3", "#"), ("4", "$"), ("5", "%"), ("6", "^"), ("7", "&"), ("8", "*"), ("9", "("), ("0", ")"), ("-", "_"), ("=", "+"), ("Backspace", "Backspace")],
    # Row 2
    [("Tab", "Tab"), ("q", "Q"), ("w", "W"), ("e", "E"), ("r", "R"), ("t", "T"), ("y", "Y"), ("u", "U"), ("i", "I"), ("o", "O"), ("p", "P"), ("[", "{"), ("]", "}"), ("\\", "|")],
    # Row 3
    [("Caps", "Caps"), ("a", "A"), ("s", "S"), ("d", "D"), ("f", "F"), ("g", "G"), ("h", "H"), ("j", "J"), ("k", "K"), ("l", "L"), (";", ":"), ("'", '"'), ("Enter", "Enter")],
    # Row 4
    [("LShift", "LShift"), ("z", "Z"), ("x", "X"), ("c", "C"), ("v", "V"), ("b", "B"), ("n", "N"), ("m", "M"), (",", "<"), (".", ">"), ("/", "?"), ("RShift", "RShift")],
    # Row 5
    [("Ctrl", "Ctrl"), ("Win", "Win"), ("Alt", "Alt"), ("Space", "Space"), ("Alt", "Alt"), ("Win", "Win"), ("Ctrl", "Ctrl")]
]

class HandsCanvas(tk.Canvas):
    def __init__(self, parent, bg="#f1f5f9", highlightthickness=0):
        super().__init__(parent, width=600, height=115, bg=bg, highlightthickness=highlightthickness)
        self.bg_color = bg
        self.fingers = {}
        self.draw_hands()
        
    def draw_hands(self):
        self.delete("all")
        
        c_lp = COLOR_LEFT_PINKY
        c_lr = COLOR_LEFT_RING
        c_lm = COLOR_LEFT_MIDDLE
        c_li = COLOR_LEFT_INDEX
        c_lt = COLOR_THUMB
        
        c_rp = COLOR_RIGHT_PINKY
        c_rr = COLOR_RIGHT_RING
        c_rm = COLOR_RIGHT_MIDDLE
        c_ri = COLOR_RIGHT_INDEX
        c_rt = COLOR_THUMB
        
        from settings import settings_manager
        theme = settings_manager.get("theme")
        is_dark = theme == "dark"
        palm_fill = "#1e293b" if is_dark else "#e2e8f0"
        palm_outline = "#334155" if is_dark else "#cbd5e1"
        text_color = "#94a3b8" if is_dark else "#64748b"

        # Draw Labels
        self.create_text(130, 105, text="LEFT HAND", font=("Segoe UI", 9, "bold"), fill=text_color)
        self.create_text(470, 105, text="RIGHT HAND", font=("Segoe UI", 9, "bold"), fill=text_color)
        
        # Left Hand Palm
        self.create_polygon(
            [120, 85, 135, 75, 150, 70, 165, 70, 180, 75, 188, 90, 178, 110, 155, 115, 125, 105],
            fill=palm_fill, outline=palm_outline, width=1.5, tags="left_palm"
        )
        
        # Left Fingers (round-capped lines)
        self.fingers["left_pinky"] = self.create_line(122, 80, 108, 50, width=10, capstyle="round", fill=c_lp)
        self.fingers["left_ring"] = self.create_line(140, 73, 130, 32, width=10, capstyle="round", fill=c_lr)
        self.fingers["left_middle"] = self.create_line(158, 70, 155, 25, width=10, capstyle="round", fill=c_lm)
        self.fingers["left_index"] = self.create_line(175, 73, 180, 30, width=10, capstyle="round", fill=c_li)
        self.fingers["left_thumb"] = self.create_line(185, 90, 208, 80, width=10, capstyle="round", fill=c_lt)
        
        # Right Hand Palm
        self.create_polygon(
            [480, 85, 465, 75, 450, 70, 435, 70, 420, 75, 412, 90, 422, 110, 445, 115, 475, 105],
            fill=palm_fill, outline=palm_outline, width=1.5, tags="right_palm"
        )
        
        # Right Fingers
        self.fingers["right_thumb"] = self.create_line(415, 90, 392, 80, width=10, capstyle="round", fill=c_rt)
        self.fingers["right_index"] = self.create_line(425, 73, 420, 30, width=10, capstyle="round", fill=c_ri)
        self.fingers["right_middle"] = self.create_line(442, 70, 445, 25, width=10, capstyle="round", fill=c_rm)
        self.fingers["right_ring"] = self.create_line(460, 73, 470, 32, width=10, capstyle="round", fill=c_rr)
        self.fingers["right_pinky"] = self.create_line(478, 80, 492, 50, width=10, capstyle="round", fill=c_rp)

    def highlight_fingers(self, target_finger, shift_finger=None):
        self.delete("glow_dot")
        self.reset_all_fingers()
        
        # Highlight main finger
        if target_finger == "thumb":
            self.itemconfig(self.fingers["left_thumb"], fill="#facc15")
            self.itemconfig(self.fingers["right_thumb"], fill="#facc15")
            
            # Glow dots for thumbs
            for thumb_name in ["left_thumb", "right_thumb"]:
                coords = self.coords(self.fingers[thumb_name])
                if coords and len(coords) >= 4:
                    self.create_oval(coords[2]-6, coords[3]-6, coords[2]+6, coords[3]+6, fill="#facc15", outline="#eab308", width=1.5, tags="glow_dot")
        else:
            if target_finger in self.fingers:
                self.itemconfig(self.fingers[target_finger], fill="#ef4444")
                coords = self.coords(self.fingers[target_finger])
                if coords and len(coords) >= 4:
                    self.create_oval(coords[2]-7, coords[3]-7, coords[2]+7, coords[3]+7, fill="#ef4444", outline="#ffffff", width=1.5, tags="glow_dot")
                    
        # Highlight shift finger if any
        if shift_finger and shift_finger in self.fingers:
            self.itemconfig(self.fingers[shift_finger], fill="#3b82f6") # Blue for Shift hand finger
            coords = self.coords(self.fingers[shift_finger])
            if coords and len(coords) >= 4:
                self.create_oval(coords[2]-6, coords[3]-6, coords[2]+6, coords[3]+6, fill="#3b82f6", outline="#ffffff", width=1.5, tags="glow_dot")

    def reset_all_fingers(self):
        self.itemconfig(self.fingers["left_pinky"], fill=COLOR_LEFT_PINKY)
        self.itemconfig(self.fingers["left_ring"], fill=COLOR_LEFT_RING)
        self.itemconfig(self.fingers["left_middle"], fill=COLOR_LEFT_MIDDLE)
        self.itemconfig(self.fingers["left_index"], fill=COLOR_LEFT_INDEX)
        self.itemconfig(self.fingers["left_thumb"], fill=COLOR_THUMB)
        
        self.itemconfig(self.fingers["right_pinky"], fill=COLOR_RIGHT_PINKY)
        self.itemconfig(self.fingers["right_ring"], fill=COLOR_RIGHT_RING)
        self.itemconfig(self.fingers["right_middle"], fill=COLOR_RIGHT_MIDDLE)
        self.itemconfig(self.fingers["right_index"], fill=COLOR_RIGHT_INDEX)
        self.itemconfig(self.fingers["right_thumb"], fill=COLOR_THUMB)


class VirtualKeyboard(tk.Frame):
    def get_key_default_bg(self):
        from settings import settings_manager
        return "#1e293b" if settings_manager.get("theme") == "dark" else "#e2e8f0"

    def get_key_default_fg(self, base_color):
        from settings import settings_manager
        if settings_manager.get("theme") == "dark" and base_color == "#1e293b":
            return "#ffffff"
        return "#1e293b"

    def __init__(self, parent, layout="English", bg="#f1f5f9"):
        super().__init__(parent, bg=bg, bd=1, relief="groove")
        self.layout_name = layout
        self.font_family = "Segoe UI"
        self.key_labels = {}
        self.target_key = None
        self.pressed_key = None
        
        self.render_keyboard()

    def render_keyboard(self):
        for widget in self.winfo_children():
            widget.destroy()
            
        self.key_labels = {}
        
        map_dict = {}
        if "Remington GAIL" in self.layout_name:
            map_dict = REMINGTON_GAIL
        elif "Inscript" in self.layout_name:
            map_dict = INSCRIPT
        elif "Krutidev" in self.layout_name:
            map_dict = KRUTIDEV
            
        # Draw keyboard rows
        for row_idx, row in enumerate(KEY_ROWS):
            row_frame = tk.Frame(self, bg=self.cget("bg"))
            row_frame.pack(fill="x", pady=2, padx=2)
            
            row_frame.grid_rowconfigure(0, weight=1)
            for col_idx, key_pair in enumerate(row):
                key_id = key_pair[0]
                shift_id = key_pair[1]
                
                width = 5
                if key_id == "Backspace": width = 14
                elif key_id == "Tab": width = 9
                elif key_id == "Caps": width = 11
                elif key_id == "Enter": width = 14
                elif key_id == "LShift": width = 16
                elif key_id == "RShift": width = 16
                elif key_id == "Space": width = 44
                elif key_id in ["Ctrl", "Win", "Alt"]: width = 8
                
                display_text = key_id
                if key_id == "Space":
                    display_text = "Space"
                elif key_id in ["LShift", "RShift"]:
                    display_text = "Shift"
                elif len(key_id) == 1:
                    if map_dict and key_id in map_dict:
                        hindi_norm = map_dict.get(key_id, "")
                        hindi_shift = map_dict.get(shift_id, "")
                        if hindi_norm == hindi_shift or not hindi_shift:
                            display_text = f"{key_id}\n{hindi_norm}"
                        else:
                            display_text = f"{key_id} {shift_id}\n{hindi_norm} {hindi_shift}"
                    else:
                        if key_id != shift_id:
                            display_text = f"{shift_id}\n{key_id}"
                            
                def_bg = self.get_key_default_bg()
                base_color = KEY_FINGERS.get(key_id, def_bg)
                key_fg = self.get_key_default_fg(base_color)
                
                key_lbl = tk.Label(
                    row_frame,
                    text=display_text,
                    font=(self.font_family, 9 if "\n" in display_text else 10, "bold"),
                    bg=base_color,
                    fg=key_fg,
                    width=width,
                    height=2 if "\n" in display_text else 1,
                    bd=1,
                    relief="raised",
                    anchor="center",
                    justify="center"
                )
                row_frame.grid_columnconfigure(col_idx, weight=width)
                key_lbl.grid(row=0, column=col_idx, sticky="nsew", padx=2)
                
                self.key_labels[key_id.lower()] = key_lbl
                if key_id != shift_id:
                    self.key_labels[shift_id.lower()] = key_lbl
                self.key_labels[key_id] = key_lbl
                self.key_labels[shift_id] = key_lbl
                
                if key_id == "LShift" or key_id == "RShift":
                    self.key_labels["shift"] = key_lbl
                    self.key_labels["lshift"] = key_lbl
                    self.key_labels["rshift"] = key_lbl
                elif key_id == "Space":
                    self.key_labels["space"] = key_lbl
                    self.key_labels[" "] = key_lbl

        # Recreate and pack HandsCanvas at the bottom
        self.hands_canvas = HandsCanvas(self, bg=self.cget("bg"))
        self.hands_canvas.pack(pady=(4, 2))

    def update_layout(self, new_layout):
        self.layout_name = new_layout
        self.render_keyboard()

    def update_font(self, font_family):
        self.font_family = font_family
        self.render_keyboard()

    def get_english_key_for_char(self, char):
        if not char or char == " ":
            return char
        if self.layout_name != "English":
            map_dict = {}
            if "Remington GAIL" in self.layout_name:
                map_dict = REMINGTON_GAIL
            elif "Inscript" in self.layout_name:
                map_dict = INSCRIPT
            elif "Krutidev" in self.layout_name:
                map_dict = KRUTIDEV
                
            for eng_key, hindi_char in map_dict.items():
                if hindi_char == char:
                    return eng_key
        return char

    def does_char_require_shift(self, char):
        if not char:
            return False
        if self.layout_name == "English":
            if char.isupper():
                return True
            if char in "~!@#$%^&*()_+{}|:\"<>?":
                return True
            return False
        else:
            map_dict = {}
            if "Remington GAIL" in self.layout_name:
                map_dict = REMINGTON_GAIL
            elif "Inscript" in self.layout_name:
                map_dict = INSCRIPT
            elif "Krutidev" in self.layout_name:
                map_dict = KRUTIDEV
                
            for eng_key, hindi_char in map_dict.items():
                if hindi_char == char:
                    if eng_key.isupper() or eng_key in "~!@#$%^&*()_+{}|:\"<>?":
                        return True
            return False

    def get_fingers_to_highlight(self, char):
        if not char:
            return "unknown", None
            
        lookup = self.get_english_key_for_char(char)
        lookup_lower = lookup.lower()
        if lookup_lower == " ":
            lookup_lower = "space"
            
        KEY_TO_FINGER_ID = {
            "`": "left_pinky", "~": "left_pinky", "1": "left_pinky", "!": "left_pinky",
            "q": "left_pinky", "a": "left_pinky", "z": "left_pinky",
            "2": "left_ring", "@": "left_ring", "w": "left_ring", "s": "left_ring", "x": "left_ring",
            "3": "left_middle", "#": "left_middle", "e": "left_middle", "d": "left_middle", "c": "left_middle",
            "4": "left_index", "$": "left_index", "5": "left_index", "%": "left_index",
            "r": "left_index", "t": "left_index", "f": "left_index", "g": "left_index", "v": "left_index", "b": "left_index",
            "space": "thumb",
            "6": "right_index", "^": "right_index", "7": "right_index", "&": "right_index",
            "y": "right_index", "u": "right_index", "h": "right_index", "j": "right_index", "n": "right_index", "m": "right_index",
            "8": "right_middle", "*": "right_middle", "i": "right_middle", "k": "right_middle", ",": "right_middle", "<": "right_middle",
            "9": "right_ring", "(": "right_ring", "o": "right_ring", "l": "right_ring", ".": "right_ring", ">": "right_ring",
            "0": "right_pinky", ")": "right_pinky", "-": "right_pinky", "_": "right_pinky",
            "=": "right_pinky", "+": "right_pinky", "backspace": "right_pinky", "p": "right_pinky",
            "[": "right_pinky", "{": "right_pinky", "]": "right_pinky", "}": "right_pinky", 
            "\\": "right_pinky", "|": "right_pinky", ";": "right_pinky", ":": "right_pinky", 
            "'": "right_pinky", '"': "right_pinky", "enter": "right_pinky", "/": "right_pinky", "?": "right_pinky"
        }
        
        finger_id = KEY_TO_FINGER_ID.get(lookup_lower, "unknown")
        
        shift_req = self.does_char_require_shift(char)
        if shift_req:
            if finger_id.startswith("left"):
                return finger_id, "right_pinky"
            elif finger_id.startswith("right"):
                return finger_id, "left_pinky"
                
        return finger_id, None

    def reset_shift_key_highlights(self):
        for s_key in ["lshift", "rshift"]:
            lbl = self.key_labels.get(s_key)
            if lbl:
                def_bg = self.get_key_default_bg()
                base_color = KEY_FINGERS.get("LShift" if s_key == "lshift" else "RShift", def_bg)
                key_fg = self.get_key_default_fg(base_color)
                lbl.config(bg=base_color, fg=key_fg)

    def highlight_next_key(self, char):
        if self.target_key:
            self.reset_key_color(self.target_key)
            
        self.reset_shift_key_highlights()
            
        self.target_key = char
        if not char:
            if hasattr(self, "hands_canvas"):
                self.hands_canvas.reset_all_fingers()
            return "None"
            
        shift_req = self.does_char_require_shift(char)
        lookup_char = self.get_english_key_for_char(char)
        if lookup_char == " ":
            lookup_char = "space"
            
        lbl = self.key_labels.get(lookup_char)
        if not lbl and len(lookup_char) == 1:
            lbl = self.key_labels.get(lookup_char.lower())
            
        if lbl:
            lbl.config(bg=COLOR_HIGHLIGHT, fg="#000000")
            
        target_finger, shift_finger = self.get_fingers_to_highlight(char)
        
        if shift_req:
            if target_finger.startswith("left"):
                shift_lbl = self.key_labels.get("rshift")
                if shift_lbl:
                    shift_lbl.config(bg="#3b82f6", fg="#ffffff")
            else:
                shift_lbl = self.key_labels.get("lshift")
                if shift_lbl:
                    shift_lbl.config(bg="#3b82f6", fg="#ffffff")
                    
        if hasattr(self, "hands_canvas"):
            self.hands_canvas.highlight_fingers(target_finger, shift_finger)
            
        return self.get_finger_hint(char)

    def get_finger_hint(self, char):
        if not char:
            return "None"
            
        target_finger, shift_finger = self.get_fingers_to_highlight(char)
        
        FINGER_NAME_MAP = {
            "left_pinky": "Left Pinky Finger",
            "left_ring": "Left Ring Finger",
            "left_middle": "Left Middle Finger",
            "left_index": "Left Index Finger",
            "thumb": "Either Thumb (Spacebar)",
            "right_index": "Right Index Finger",
            "right_middle": "Right Middle Finger",
            "right_ring": "Right Ring Finger",
            "right_pinky": "Right Pinky Finger"
        }
        
        main_name = FINGER_NAME_MAP.get(target_finger, "Any Finger")
        if shift_finger:
            shift_name = FINGER_NAME_MAP.get(shift_finger, "Shift Key")
            return f"{main_name} + {shift_name} [Shift]"
        return main_name

    def animate_key_press(self, char):
        lookup_char = char
        if char == " ":
            lookup_char = "space"
            
        lbl = self.key_labels.get(lookup_char)
        if not lbl and len(char) == 1:
            lbl = self.key_labels.get(char.lower())
            
        if lbl:
            lbl.config(bg=COLOR_PRESSED, fg="#000000")
            self.after(100, lambda l=lbl, c=char: self.reset_key_color_by_lbl(l, c))

    def reset_key_color_by_lbl(self, lbl, char):
        if char == self.target_key:
            lbl.config(bg=COLOR_HIGHLIGHT, fg="#000000")
        else:
            lookup = self.get_english_key_for_char(char)
            if lookup == " ":
                lookup = "Space"
            def_bg = self.get_key_default_bg()
            base_color = KEY_FINGERS.get(lookup, def_bg)
            if base_color == def_bg and len(lookup) == 1:
                base_color = KEY_FINGERS.get(lookup.lower(), def_bg)
            key_fg = self.get_key_default_fg(base_color)
            lbl.config(bg=base_color, fg=key_fg)

    def reset_key_color(self, char):
        lookup_char = self.get_english_key_for_char(char)
        if lookup_char == " ":
            lookup_char = "space"
            
        lbl = self.key_labels.get(lookup_char)
        if not lbl and len(lookup_char) == 1:
            lbl = self.key_labels.get(lookup_char.lower())
            
        if lbl:
            lookup = lookup_char
            if lookup == " ":
                lookup = "Space"
            def_bg = self.get_key_default_bg()
            base_color = KEY_FINGERS.get(lookup, def_bg)
            if base_color == def_bg and len(lookup_char) == 1:
                base_color = KEY_FINGERS.get(lookup_char.lower(), def_bg)
            key_fg = self.get_key_default_fg(base_color)
            lbl.config(bg=base_color, fg=key_fg)
