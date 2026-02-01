import math
import random
import string
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


class _Tooltip:
    def __init__(self, widget, text, delay=600):
        self.widget = widget
        self.text = text
        self.delay = delay
        self._after_id = None
        self.tip = None
        widget.bind("<Enter>", self._on_enter, add=True)
        widget.bind("<Leave>", self._on_leave, add=True)
        widget.bind("<Motion>", self._on_motion, add=True)

    def _on_enter(self, _):
        self._schedule()

    def _on_motion(self, _):
        self._schedule()

    def _on_leave(self, _):
        self._cancel()
        self._hide()

    def _schedule(self):
        self._cancel()
        self._after_id = self.widget.after(self.delay, self._show)

    def _cancel(self):
        if self._after_id:
            try:
                self.widget.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _show(self):
        if self.tip or not self.text:
            return
        x, y, cx, cy = self.widget.bbox("insert") if self.widget.winfo_class() == 'Entry' else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 12
        y += self.widget.winfo_rooty() + 24
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(self.tip, text=self.text, bg="#111827", fg="#e5e7eb", relief=tk.SOLID, borderwidth=1,
                       font=("Segoe UI", 9), padx=6, pady=3)
        lbl.pack()

    def _hide(self):
        if self.tip:
            try:
                self.tip.destroy()
            except Exception:
                pass
            self.tip = None


class PasswordGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Password Generator")
        self.geometry("820x560")
        self.minsize(760, 520)
        self.configure(bg="#0f172a")
        self._system_rng = random.SystemRandom()
        self._history = []
        self._build_style()
        self._build_ui()
        self._bind_shortcuts()

    def _build_style(self):
        self.option_add("*Font", "{Segoe UI} 10")
        self.option_add("*TButton*Font", "{Segoe UI} 10 bold")
        self.option_add("*TLabelframe*Label*Font", "{Segoe UI} 10 bold")
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        fg = "#e5e7eb"
        bg = "#0f172a"
        surface = "#111827"
        accent = "#22d3ee"
        style.configure("TFrame", background=bg)
        style.configure("Surface.TFrame", background=surface)
        style.configure("Heading.TLabel", background=bg, foreground=fg, font=("Segoe UI", 18, "bold"))
        style.configure("Sub.TLabel", background=bg, foreground="#94a3b8")
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("Surface.TLabel", background=surface, foreground=fg)
        style.configure("TCheckbutton", background=bg, foreground=fg)
        style.configure("TMenubutton", background=bg, foreground=fg)
        style.configure("TSpinbox", fieldbackground="#0b1220", background="#0b1220", foreground=fg)
        style.configure("TEntry", fieldbackground="#0b1220", background="#0b1220", foreground=fg)
        style.configure("TScale", background=bg)
        style.configure("TProgressbar", background=accent, troughcolor="#0b1220", darkcolor=accent, lightcolor=accent)
        style.configure("Accent.TButton", background=accent, foreground="#0b1220")
        style.map("Accent.TButton", background=[("active", "#67e8f9")])
        style.configure("Primary.TButton", background="#22d3ee", foreground="#0b1220")
        style.map("Primary.TButton", background=[("active", "#06b6d4")])
        style.configure("Ghost.TButton", background=surface, foreground=fg)
        style.map("Ghost.TButton", background=[("active", "#1f2937")])
        style.configure("Danger.TButton", background="#f87171", foreground="#111827")
        style.map("Danger.TButton", background=[("active", "#ef4444")])

    def _build_ui(self):
        container = ttk.Frame(self, style="TFrame")
        container.pack(fill=tk.BOTH, expand=True, padx=18, pady=18)

        header = ttk.Frame(container, style="TFrame")
        header.pack(fill=tk.X)
        ttk.Label(header, text="Password Generator", style="Heading.TLabel").pack(anchor=tk.W)
        ttk.Label(header, text="Generate strong, unique passwords with full control over length and character sets.", style="Sub.TLabel").pack(anchor=tk.W, pady=(4, 14))
        # Gradient accent bar
        self._accent = tk.Canvas(header, height=6, highlightthickness=0, bg="#0f172a")
        self._accent.pack(fill=tk.X, pady=(0, 8))
        self._accent.bind("<Configure>", lambda e: self._draw_accent())

        body = ttk.Frame(container, style="TFrame")
        body.pack(fill=tk.BOTH, expand=True)

        left = ttk.Labelframe(body, text="Settings")
        left.configure(style="Surface.TFrame")
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        right = ttk.Labelframe(body, text="History")
        right.configure(style="Surface.TFrame")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        settings = ttk.Frame(left, style="Surface.TFrame")
        settings.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)

        length_row = ttk.Frame(settings, style="Surface.TFrame")
        length_row.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(length_row, text="Length:", style="Surface.TLabel").pack(side=tk.LEFT)
        self.length_var = tk.IntVar(value=12)
        self.length_scale = ttk.Scale(length_row, from_=4, to=64, orient=tk.HORIZONTAL, command=self._on_scale_change, length=250)
        self.length_scale.set(self.length_var.get())
        self.length_scale.pack(side=tk.LEFT, padx=10)
        self.length_spin = ttk.Spinbox(length_row, from_=4, to=64, width=5, textvariable=self.length_var, command=self._sync_scale)
        self.length_spin.pack(side=tk.LEFT)

        cset = ttk.Frame(settings, style="Surface.TFrame")
        cset.pack(fill=tk.X, pady=(0, 10))
        self.use_lower = tk.BooleanVar(value=True)
        self.use_upper = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)
        self.avoid_ambiguous = tk.BooleanVar(value=True)
        ttk.Checkbutton(cset, text="Lowercase a-z", variable=self.use_lower, style="TCheckbutton", command=self._update_strength).grid(row=0, column=0, sticky="w")
        ttk.Checkbutton(cset, text="Uppercase A-Z", variable=self.use_upper, style="TCheckbutton", command=self._update_strength).grid(row=0, column=1, sticky="w", padx=18)
        ttk.Checkbutton(cset, text="Digits 0-9", variable=self.use_digits, style="TCheckbutton", command=self._update_strength).grid(row=1, column=0, sticky="w", pady=6)
        ttk.Checkbutton(cset, text="Symbols !@#…", variable=self.use_symbols, style="TCheckbutton", command=self._update_strength).grid(row=1, column=1, sticky="w", padx=18)
        ttk.Checkbutton(cset, text="Avoid ambiguous (O0l1I|)", variable=self.avoid_ambiguous, style="TCheckbutton", command=self._update_strength).grid(row=2, column=0, columnspan=2, sticky="w", pady=(6,0))

        # Presets
        presets = ttk.Frame(settings, style="Surface.TFrame")
        presets.pack(fill=tk.X, pady=(2, 8))
        ttk.Label(presets, text="Presets:", style="Surface.TLabel").pack(side=tk.LEFT)
        btn_quick = ttk.Button(presets, text="Quick Strong", style="Ghost.TButton", command=lambda: self._apply_preset("quick"))
        btn_quick.pack(side=tk.LEFT, padx=(8, 4))
        btn_ultra = ttk.Button(presets, text="Ultra 24", style="Ghost.TButton", command=lambda: self._apply_preset("ultra"))
        btn_ultra.pack(side=tk.LEFT, padx=4)
        btn_pin = ttk.Button(presets, text="PIN 6", style="Ghost.TButton", command=lambda: self._apply_preset("pin"))
        btn_pin.pack(side=tk.LEFT, padx=4)

        gen_row = ttk.Frame(settings, style="Surface.TFrame")
        gen_row.pack(fill=tk.X, pady=(6, 8))
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(gen_row, textvariable=self.password_var, width=44, font=("Consolas", 12))
        self.password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self._hidden = True
        self.password_entry.configure(show="•")
        self.toggle_btn = ttk.Button(gen_row, text="Show", style="Ghost.TButton", command=self._toggle_visibility, width=8)
        self.toggle_btn.pack(side=tk.LEFT, padx=(8, 0))
        # Context menu
        self._menu = tk.Menu(self, tearoff=False)
        self._menu.add_command(label="Copy", command=self._copy)
        self._menu.add_command(label="Generate", command=self._generate)
        self._menu.add_separator()
        self._menu.add_command(label="Clear", command=self._clear)
        self.password_entry.bind("<Button-3>", self._show_menu)

        action_row = ttk.Frame(settings, style="Surface.TFrame")
        action_row.pack(fill=tk.X, pady=(4, 8))
        ttk.Button(action_row, text="Generate", style="Primary.TButton", command=self._generate).pack(side=tk.LEFT)
        ttk.Button(action_row, text="Copy", style="Accent.TButton", command=self._copy).pack(side=tk.LEFT, padx=8)
        ttk.Button(action_row, text="Save…", style="Ghost.TButton", command=self._save).pack(side=tk.LEFT)
        ttk.Button(action_row, text="Clear", style="Danger.TButton", command=self._clear).pack(side=tk.RIGHT)
        self.auto_copy = tk.BooleanVar(value=False)
        ttk.Checkbutton(action_row, text="Auto copy", variable=self.auto_copy, style="TCheckbutton").pack(side=tk.RIGHT, padx=(0, 8))

        meter_frame = ttk.Frame(settings, style="Surface.TFrame")
        meter_frame.pack(fill=tk.X, pady=(8, 2))
        ttk.Label(meter_frame, text="Strength:", style="Surface.TLabel").pack(side=tk.LEFT)
        self.strength_bar = ttk.Progressbar(meter_frame, length=260, mode="determinate")
        self.strength_bar.pack(side=tk.LEFT, padx=10)
        self.strength_text = ttk.Label(meter_frame, text="–", style="Surface.TLabel")
        self.strength_text.pack(side=tk.LEFT)

        hint = ttk.Label(settings, text="Tip: combine all sets and use 16+ length for best security.", style="Sub.TLabel")
        hint.pack(anchor=tk.W, pady=(4, 0))

        right_wrap = ttk.Frame(right, style="Surface.TFrame")
        right_wrap.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)
        self.history = tk.Listbox(right_wrap, activestyle="none", selectmode=tk.BROWSE, bg="#0b1220", fg="#e5e7eb", highlightthickness=0, relief=tk.FLAT, font=("Consolas", 10))
        self.history.pack(fill=tk.BOTH, expand=True)
        self.history.bind("<Double-Button-1>", self._on_history_double)

        footer = ttk.Frame(container, style="TFrame")
        footer.pack(fill=tk.X, pady=(10, 0))
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(footer, textvariable=self.status_var, style="Sub.TLabel").pack(side=tk.LEFT)

        self._update_strength()
        # Tooltips
        _Tooltip(self.toggle_btn, "Show/Hide password")
        for w, t in (
            (btn_quick, "16 chars, all sets, avoids ambiguous"),
            (btn_ultra, "24 chars, all sets, avoids ambiguous"),
            (btn_pin, "6 digits only"),
        ):
            _Tooltip(w, t)

    def _on_scale_change(self, _):
        self.length_var.set(round(self.length_scale.get()))
        if not hasattr(self, "use_lower"):
            return
        self._update_strength()

    def _sync_scale(self, *args):
        try:
            v = int(self.length_var.get())
            if not (4 <= v <= 64):
                v = max(4, min(64, v))
                self.length_var.set(v)
            self.length_scale.set(v)
            if hasattr(self, "use_lower"):
                self._update_strength()
        except (tk.TclError, ValueError):
            pass

    def _charset(self):
        chars = ""
        if self.use_lower.get():
            chars += string.ascii_lowercase
        if self.use_upper.get():
            chars += string.ascii_uppercase
        if self.use_digits.get():
            chars += string.digits
        if self.use_symbols.get():
            chars += string.punctuation
        if self.avoid_ambiguous.get():
            ambiguous = "O0oIl1|`'\"{}[]()<>;:,. "
            chars = "".join(c for c in chars if c not in ambiguous)
        return chars

    def _apply_preset(self, name: str):
        if name == "quick":
            self.length_var.set(16)
            self.use_lower.set(True)
            self.use_upper.set(True)
            self.use_digits.set(True)
            self.use_symbols.set(True)
            self.avoid_ambiguous.set(True)
        elif name == "ultra":
            self.length_var.set(24)
            self.use_lower.set(True)
            self.use_upper.set(True)
            self.use_digits.set(True)
            self.use_symbols.set(True)
            self.avoid_ambiguous.set(True)
        elif name == "pin":
            self.length_var.set(6)
            self.use_lower.set(False)
            self.use_upper.set(False)
            self.use_digits.set(True)
            self.use_symbols.set(False)
            self.avoid_ambiguous.set(False)
        self.length_scale.set(self.length_var.get())
        self._update_strength()

    def _generate(self):
        length = int(self.length_var.get())
        chars = self._charset()
        if not chars:
            messagebox.showwarning("Selection required", "Select at least one character set.")
            return
        password = "".join(self._system_rng.choice(chars) for _ in range(length))
        self.password_var.set(password)
        self._append_history(password)
        self._update_strength()
        if self.auto_copy.get():
            self._copy()
            self._flash_status("Generated and copied")
        else:
            self._flash_status("Generated new password")

    def _append_history(self, pwd):
        if not pwd:
            return
        self._history.insert(0, pwd)
        self._history = self._history[:50]
        self.history.delete(0, tk.END)
        for p in self._history:
            self.history.insert(tk.END, p)

    def _copy(self):
        pwd = self.password_var.get()
        if not pwd:
            self._flash_status("Nothing to copy")
            return
        self.clipboard_clear()
        self.clipboard_append(pwd)
        self._flash_status("Copied to clipboard")

    def _save(self):
        pwd = self.password_var.get()
        if not pwd:
            self._flash_status("Nothing to save")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")], title="Save password")
        if not path:
            return
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(pwd + "\n")
            self._flash_status("Saved to file")
        except OSError as e:
            messagebox.showerror("Save failed", str(e))

    def _clear(self):
        self.password_var.set("")
        self._flash_status("Cleared")

    def _toggle_visibility(self):
        self._hidden = not self._hidden
        if self._hidden:
            self.password_entry.configure(show="•")
            self.toggle_btn.configure(text="Show")
        else:
            self.password_entry.configure(show="")
            self.toggle_btn.configure(text="Hide")

    def _entropy_bits(self, length, pool_size):
        if length <= 0 or pool_size <= 1:
            return 0.0
        return length * math.log2(pool_size)

    def _update_strength(self):
        length = int(self.length_var.get())
        pool = len(self._charset())
        e = self._entropy_bits(length, pool)
        pct = max(0, min(100, int(min(e, 100))))
        self.strength_bar["value"] = pct
        label, color = self._strength_label_color(e)
        self.strength_text.configure(text=label)
        style = ttk.Style(self)
        style.configure("TProgressbar", background=color, darkcolor=color, lightcolor=color)

    def _strength_label_color(self, entropy):
        if entropy < 28:
            return "Weak", "#f87171"
        if entropy < 36:
            return "Fair", "#f59e0b"
        if entropy < 60:
            return "Strong", "#34d399"
        return "Very strong", "#22d3ee"

    def _on_history_double(self, _):
        sel = self.history.curselection()
        if not sel:
            return
        pwd = self.history.get(sel[0])
        self.password_var.set(pwd)
        self._copy()

    def _bind_shortcuts(self):
        self.bind("<Return>", lambda e: self._generate())
        self.bind("<Control-g>", lambda e: self._generate())
        self.bind("<Control-Shift-C>", lambda e: self._copy())
        self.bind("<Control-s>", lambda e: self._save())
        self.bind("<Control-l>", lambda e: self._clear())
        self.bind("<Control-h>", lambda e: self._toggle_visibility())

    def _flash_status(self, text, ms=1800):
        self.status_var.set(text)
        def reset():
            if self.status_var.get() == text:
                self.status_var.set("Ready")
        self.after(ms, reset)

    def _show_menu(self, event):
        try:
            self._menu.tk_popup(event.x_root, event.y_root)
        finally:
            self._menu.grab_release()

    def _draw_accent(self):
        c = self._accent
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w <= 0 or h <= 0:
            return
        # Simple horizontal gradient using multiple rectangles
        steps = 40
        colors = ["#22d3ee", "#34d399", "#f59e0b", "#f87171", "#22d3ee"]
        for i in range(steps):
            t = i / (steps - 1)
            # pick segment
            seg = int(t * (len(colors) - 1))
            t2 = (t * (len(colors) - 1)) - seg
            def lerp(a, b, t):
                return int(a + (b - a) * t)
            def to_rgb(hexv):
                return tuple(int(hexv[j:j+2], 16) for j in (1, 3, 5))
            def to_hex(rgb):
                return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
            c1 = to_rgb(colors[seg])
            c2 = to_rgb(colors[min(seg+1, len(colors)-1)])
            mix = (lerp(c1[0], c2[0], t2), lerp(c1[1], c2[1], t2), lerp(c1[2], c2[2], t2))
            x0 = int(i * w / steps)
            x1 = int((i + 1) * w / steps)
            c.create_rectangle(x0, 0, x1, h, outline="", fill=to_hex(mix))


if __name__ == "__main__":
    app = PasswordGeneratorApp()
    app.mainloop()
