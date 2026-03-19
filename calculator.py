import tkinter as tk
from tkinter import ttk, messagebox
import math
import cmath
import statistics
import re


# ─────────────────────────────────────────────
#  COLOR PALETTE & FONTS
# ─────────────────────────────────────────────
BG        = "#0d0d0d"
PANEL     = "#161616"
SURFACE   = "#1e1e1e"
SURFACE2  = "#252525"
ACCENT    = "#00e5ff"
ACCENT2   = "#7c3aed"
ACCENT3   = "#ff6b6b"
GOLD      = "#ffd700"
TEXT      = "#f0f0f0"
SUBTEXT   = "#888888"
BTN_OP    = "#1c2a2e"
BTN_NUM   = "#1a1a1a"
BTN_EQ    = "#00e5ff"
BTN_CLEAR = "#2a1a1a"
BTN_SCI   = "#1a1a2a"

FONT_DISPLAY = ("Courier New", 32, "bold")
FONT_EXPR    = ("Courier New", 13)
FONT_BTN     = ("Courier New", 14, "bold")
FONT_BTN_SM  = ("Courier New", 11, "bold")
FONT_TITLE   = ("Courier New", 11, "bold")
FONT_HISTORY = ("Courier New", 10)


class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.geometry(f"+{x}+{y}")
        lbl = tk.Label(self.tip, text=self.text, background="#222", foreground=ACCENT,
                       font=("Courier New", 9), padx=6, pady=3,
                       relief="flat", borderwidth=1)
        lbl.pack()

    def hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CALC · ULTRA")
        self.configure(bg=BG)
        self.resizable(False, False)

        self.expression = ""
        self.history = []
        self.mode = tk.StringVar(value="Standard")
        self.angle_unit = tk.StringVar(value="DEG")
        self.memory = 0.0

        self._build_ui()
        self.bind("<Key>", self._keyboard_handler)
        self.update_display()

    # ─── UI CONSTRUCTION ──────────────────────
    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=12, pady=(10, 0))

        title_lbl = tk.Label(header, text="⬡  C A L C · U L T R A",
                             bg=BG, fg=ACCENT, font=("Courier New", 13, "bold"))
        title_lbl.pack(side="left")

        # Mode selector
        mode_frame = tk.Frame(header, bg=BG)
        mode_frame.pack(side="right")
        for m in ("Standard", "Scientific", "History"):
            btn = tk.Button(mode_frame, text=m,
                            bg=SURFACE, fg=SUBTEXT,
                            activebackground=ACCENT, activeforeground=BG,
                            font=("Courier New", 9, "bold"),
                            relief="flat", padx=8, pady=3, cursor="hand2",
                            command=lambda x=m: self._switch_mode(x))
            btn.pack(side="left", padx=2)
            setattr(self, f"_mode_btn_{m}", btn)
        self._highlight_mode_btn("Standard")

        # Thin accent line
        tk.Frame(self, bg=ACCENT, height=1).pack(fill="x", padx=12, pady=(6, 0))

        # Main container (notebook-style via frames)
        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)

        self._build_standard_panel()
        self._build_scientific_panel()
        self._build_history_panel()

        self._switch_mode("Standard")

    def _highlight_mode_btn(self, active):
        for m in ("Standard", "Scientific", "History"):
            btn = getattr(self, f"_mode_btn_{m}")
            if m == active:
                btn.configure(bg=ACCENT, fg=BG)
            else:
                btn.configure(bg=SURFACE, fg=SUBTEXT)

    def _switch_mode(self, mode):
        self.mode.set(mode)
        self._highlight_mode_btn(mode)
        for panel in (self.std_frame, self.sci_frame, self.hist_frame):
            panel.pack_forget()
        if mode == "Standard":
            self.std_frame.pack(fill="both", expand=True, padx=12, pady=8)
        elif mode == "Scientific":
            self.sci_frame.pack(fill="both", expand=True, padx=12, pady=8)
        else:
            self.hist_frame.pack(fill="both", expand=True, padx=12, pady=8)
            self._refresh_history()

    # ─── DISPLAY ──────────────────────────────
    def _build_display(self, parent):
        disp = tk.Frame(parent, bg=SURFACE, bd=0)
        disp.pack(fill="x", pady=(0, 8))

        inner = tk.Frame(disp, bg=SURFACE, padx=12, pady=8)
        inner.pack(fill="x")

        # Angle / Memory indicators
        ind_frame = tk.Frame(inner, bg=SURFACE)
        ind_frame.pack(fill="x")
        self.angle_lbl = tk.Label(ind_frame, textvariable=self.angle_unit,
                                  bg=SURFACE, fg=ACCENT2, font=("Courier New", 9, "bold"))
        self.angle_lbl.pack(side="left")
        self.mem_lbl = tk.Label(ind_frame, text="",
                                bg=SURFACE, fg=GOLD, font=("Courier New", 9, "bold"))
        self.mem_lbl.pack(side="right")

        # Expression line
        self.expr_var = tk.StringVar()
        expr_lbl = tk.Label(inner, textvariable=self.expr_var,
                            bg=SURFACE, fg=SUBTEXT, font=FONT_EXPR,
                            anchor="e", wraplength=340, justify="right")
        expr_lbl.pack(fill="x")

        # Main display
        self.display_var = tk.StringVar(value="0")
        disp_lbl = tk.Label(inner, textvariable=self.display_var,
                            bg=SURFACE, fg=TEXT, font=FONT_DISPLAY,
                            anchor="e")
        disp_lbl.pack(fill="x")

        # Thin bottom accent
        tk.Frame(disp, bg=ACCENT2, height=2).pack(fill="x")
        return disp

    # ─── STANDARD PANEL ───────────────────────
    def _build_standard_panel(self):
        self.std_frame = tk.Frame(self.container, bg=BG)
        self._build_display(self.std_frame)

        buttons = [
            [("C", "clear", BTN_CLEAR, ACCENT3),
             ("±", "negate", BTN_OP, ACCENT),
             ("%", "percent", BTN_OP, ACCENT),
             ("÷", "/", BTN_OP, ACCENT)],

            [("7", "7", BTN_NUM, TEXT),
             ("8", "8", BTN_NUM, TEXT),
             ("9", "9", BTN_NUM, TEXT),
             ("×", "*", BTN_OP, ACCENT)],

            [("4", "4", BTN_NUM, TEXT),
             ("5", "5", BTN_NUM, TEXT),
             ("6", "6", BTN_NUM, TEXT),
             ("−", "-", BTN_OP, ACCENT)],

            [("1", "1", BTN_NUM, TEXT),
             ("2", "2", BTN_NUM, TEXT),
             ("3", "3", BTN_NUM, TEXT),
             ("+", "+", BTN_OP, ACCENT)],

            [("⌫", "backspace", BTN_CLEAR, ACCENT3),
             ("0", "0", BTN_NUM, TEXT),
             (".", ".", BTN_NUM, TEXT),
             ("=", "=", BTN_EQ, BG)],
        ]
        self._render_button_grid(self.std_frame, buttons)

    # ─── SCIENTIFIC PANEL ─────────────────────
    def _build_scientific_panel(self):
        self.sci_frame = tk.Frame(self.container, bg=BG)
        self._build_display(self.sci_frame)

        # Angle toggle
        ang_frame = tk.Frame(self.sci_frame, bg=BG)
        ang_frame.pack(fill="x", pady=(0, 4))
        tk.Label(ang_frame, text="Angle:", bg=BG, fg=SUBTEXT,
                 font=("Courier New", 9)).pack(side="left", padx=(2, 6))
        for unit in ("DEG", "RAD", "GRAD"):
            b = tk.Button(ang_frame, text=unit,
                          bg=SURFACE, fg=SUBTEXT,
                          activebackground=ACCENT2, activeforeground=TEXT,
                          font=("Courier New", 9, "bold"), relief="flat",
                          padx=6, pady=1, cursor="hand2",
                          command=lambda u=unit: self._set_angle(u))
            b.pack(side="left", padx=1)
            setattr(self, f"_ang_btn_{unit}", b)
        self._update_angle_btns()

        sci_buttons = [
            # Row 0
            [("sin", "sin(", BTN_SCI, ACCENT),
             ("cos", "cos(", BTN_SCI, ACCENT),
             ("tan", "tan(", BTN_SCI, ACCENT),
             ("π", "pi", BTN_SCI, GOLD),
             ("e", "e_const", BTN_SCI, GOLD)],

            [("asin", "asin(", BTN_SCI, ACCENT2),
             ("acos", "acos(", BTN_SCI, ACCENT2),
             ("atan", "atan(", BTN_SCI, ACCENT2),
             ("x²", "sq", BTN_SCI, ACCENT),
             ("x³", "cub", BTN_SCI, ACCENT)],

            [("√", "sqrt(", BTN_SCI, ACCENT),
             ("∛", "cbrt(", BTN_SCI, ACCENT),
             ("xʸ", "**", BTN_OP, ACCENT),
             ("log", "log10(", BTN_SCI, ACCENT),
             ("ln", "log(", BTN_SCI, ACCENT)],

            [("log₂", "log2(", BTN_SCI, ACCENT),
             ("10ˣ", "10pow", BTN_SCI, ACCENT),
             ("eˣ", "exp(", BTN_SCI, ACCENT),
             ("n!", "fact(", BTN_SCI, GOLD),
             ("|x|", "abs(", BTN_SCI, ACCENT)],

            [("(", "(", BTN_OP, ACCENT),
             (")", ")", BTN_OP, ACCENT),
             ("1/x", "inv", BTN_SCI, ACCENT),
             ("mod", "%", BTN_OP, ACCENT),
             ("EE", "e_sci", BTN_SCI, ACCENT2)],

            # Memory row
            [("MC", "mc", BTN_SCI, ACCENT3),
             ("MR", "mr", BTN_SCI, GOLD),
             ("M+", "mplus", BTN_SCI, ACCENT),
             ("M−", "mminus", BTN_SCI, ACCENT),
             ("MS", "ms", BTN_SCI, ACCENT2)],

            # Number pad
            [("C", "clear", BTN_CLEAR, ACCENT3),
             ("±", "negate", BTN_OP, ACCENT),
             ("%", "percent", BTN_OP, ACCENT),
             ("⌫", "backspace", BTN_CLEAR, ACCENT3),
             ("÷", "/", BTN_OP, ACCENT)],

            [("7", "7", BTN_NUM, TEXT),
             ("8", "8", BTN_NUM, TEXT),
             ("9", "9", BTN_NUM, TEXT),
             ("×", "*", BTN_OP, ACCENT),
             ("−", "-", BTN_OP, ACCENT)],

            [("4", "4", BTN_NUM, TEXT),
             ("5", "5", BTN_NUM, TEXT),
             ("6", "6", BTN_NUM, TEXT),
             ("+", "+", BTN_OP, ACCENT),
             (".", ".", BTN_NUM, TEXT)],

            [("1", "1", BTN_NUM, TEXT),
             ("2", "2", BTN_NUM, TEXT),
             ("3", "3", BTN_NUM, TEXT),
             ("0", "0", BTN_NUM, TEXT),
             ("=", "=", BTN_EQ, BG)],
        ]
        self._render_button_grid(self.sci_frame, sci_buttons, btn_size=(58, 36), font=FONT_BTN_SM)

    # ─── HISTORY PANEL ────────────────────────
    def _build_history_panel(self):
        self.hist_frame = tk.Frame(self.container, bg=BG)

        tk.Label(self.hist_frame, text="CALCULATION HISTORY",
                 bg=BG, fg=ACCENT, font=("Courier New", 11, "bold")).pack(anchor="w", pady=(4, 6))

        list_frame = tk.Frame(self.hist_frame, bg=SURFACE, bd=1, relief="flat")
        list_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame, bg=SURFACE, troughcolor=SURFACE,
                                 activebackground=ACCENT)
        scrollbar.pack(side="right", fill="y")

        self.hist_listbox = tk.Listbox(list_frame, bg=SURFACE, fg=TEXT,
                                       font=FONT_HISTORY,
                                       selectbackground=ACCENT2, selectforeground=TEXT,
                                       borderwidth=0, highlightthickness=0,
                                       yscrollcommand=scrollbar.set,
                                       activestyle="none")
        self.hist_listbox.pack(fill="both", expand=True, padx=6, pady=4)
        scrollbar.config(command=self.hist_listbox.yview)
        self.hist_listbox.bind("<Double-Button-1>", self._load_from_history)

        btn_row = tk.Frame(self.hist_frame, bg=BG)
        btn_row.pack(fill="x", pady=(6, 0))
        tk.Button(btn_row, text="CLEAR HISTORY",
                  bg=BTN_CLEAR, fg=ACCENT3,
                  font=("Courier New", 10, "bold"), relief="flat",
                  padx=10, pady=5, cursor="hand2",
                  command=self._clear_history).pack(side="right")
        tk.Label(btn_row, text="Double-click to reuse", bg=BG, fg=SUBTEXT,
                 font=("Courier New", 9)).pack(side="left")

    def _refresh_history(self):
        self.hist_listbox.delete(0, tk.END)
        for i, (expr, result) in enumerate(reversed(self.history), 1):
            self.hist_listbox.insert(tk.END, f"  {i:>3}.  {expr}  =  {result}")
        if not self.history:
            self.hist_listbox.insert(tk.END, "  No calculations yet.")

    def _load_from_history(self, event):
        sel = self.hist_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        entry = self.history[-(idx + 1)]
        self.expression = str(entry[1])
        self.update_display()
        self._switch_mode("Standard")

    def _clear_history(self):
        self.history.clear()
        self._refresh_history()

    # ─── BUTTON RENDERING ─────────────────────
    def _render_button_grid(self, parent, rows, btn_size=(72, 52), font=FONT_BTN):
        grid = tk.Frame(parent, bg=BG)
        grid.pack(fill="both", expand=True)
        for r, row in enumerate(rows):
            for c, (label, cmd, bg, fg) in enumerate(row):
                is_eq = (cmd == "=")
                b = tk.Button(
                    grid,
                    text=label,
                    width=btn_size[0] // 10,
                    bg=BTN_EQ if is_eq else bg,
                    fg=BG if is_eq else fg,
                    activebackground=ACCENT if not is_eq else "#00b8cc",
                    activeforeground=BG,
                    font=font,
                    relief="flat",
                    borderwidth=0,
                    cursor="hand2",
                    command=lambda x=cmd: self._btn_press(x)
                )
                b.grid(row=r, column=c, padx=2, pady=2,
                       ipadx=4, ipady=8 if btn_size[1] > 40 else 4,
                       sticky="nsew")
                # Hover effects
                b.bind("<Enter>", lambda e, btn=b, iseq=is_eq:
                       btn.configure(bg="#00c8e0" if iseq else SURFACE2))
                b.bind("<Leave>", lambda e, btn=b, iseq=is_eq, orig_bg=BTN_EQ if is_eq else bg:
                       btn.configure(bg=orig_bg))
                grid.columnconfigure(c, weight=1)
            grid.rowconfigure(r, weight=1)

    # ─── BUTTON PRESS HANDLER ─────────────────
    def _btn_press(self, cmd):
        if cmd == "clear":
            self.expression = ""
        elif cmd == "backspace":
            self.expression = self.expression[:-1]
        elif cmd == "=":
            self._evaluate()
            return
        elif cmd == "negate":
            self._negate()
        elif cmd == "percent":
            self._percent()
        elif cmd in ("sin(", "cos(", "tan(", "asin(", "acos(", "atan(",
                     "sqrt(", "cbrt(", "log10(", "log(", "log2(", "exp(", "abs(", "fact("):
            self.expression += cmd
        elif cmd == "pi":
            self.expression += "π"
        elif cmd == "e_const":
            self.expression += "e"
        elif cmd == "sq":
            self.expression += "**2"
        elif cmd == "cub":
            self.expression += "**3"
        elif cmd == "inv":
            self.expression += "1/("
        elif cmd == "10pow":
            self.expression += "10**("
        elif cmd == "e_sci":
            self.expression += "*10**"
        elif cmd == "mc":
            self.memory = 0.0; self._update_mem_lbl()
        elif cmd == "mr":
            self.expression += str(self.memory)
        elif cmd == "mplus":
            try: self.memory += float(self._safe_eval(self.expression)); self._update_mem_lbl()
            except: pass
        elif cmd == "mminus":
            try: self.memory -= float(self._safe_eval(self.expression)); self._update_mem_lbl()
            except: pass
        elif cmd == "ms":
            try: self.memory = float(self._safe_eval(self.expression)); self._update_mem_lbl()
            except: pass
        else:
            self.expression += cmd
        self.update_display()

    # ─── EVALUATION ───────────────────────────
    def _evaluate(self):
        expr = self.expression.strip()
        if not expr:
            return
        try:
            result = self._safe_eval(expr)
            # Format result
            if isinstance(result, complex):
                res_str = self._fmt(result.real) + ("+" if result.imag >= 0 else "") + self._fmt(result.imag) + "j"
            else:
                res_str = self._fmt(result)

            self.history.append((expr, res_str))
            self.expr_var.set(expr + " =")
            self.expression = res_str
            self.display_var.set(res_str)
        except ZeroDivisionError:
            self._show_error("Division by Zero")
        except OverflowError:
            self._show_error("Overflow")
        except ValueError as ve:
            self._show_error(str(ve)[:30])
        except Exception as ex:
            self._show_error("Syntax Error")

    def _safe_eval(self, expr):
        # Replace display symbols
        expr = expr.replace("π", str(math.pi))
        expr = re.sub(r'(?<!\w)e(?!\w)', str(math.e), expr)
        expr = expr.replace("÷", "/").replace("×", "*").replace("−", "-")

        # Replace function names
        def trig(name, x):
            rad = self._to_rad(x)
            return getattr(math, name)(rad)

        def atrig(name, x):
            result = getattr(math, name)(x)
            return self._from_rad(result)

        def fact(n):
            if n < 0 or n != int(n):
                raise ValueError("Factorial undefined")
            return math.factorial(int(n))

        safe_funcs = {
            "sin": lambda x: trig("sin", x),
            "cos": lambda x: trig("cos", x),
            "tan": lambda x: trig("tan", x),
            "asin": lambda x: atrig("asin", x),
            "acos": lambda x: atrig("acos", x),
            "atan": lambda x: atrig("atan", x),
            "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1/3), x),
            "log10": math.log10,
            "log": math.log,
            "log2": math.log2,
            "exp": math.exp,
            "abs": abs,
            "fact": fact,
            "pi": math.pi,
            "e": math.e,
        }

        # Implicit multiplication: 2( → 2*(
        expr = re.sub(r'(\d)(\()', r'\1*\2', expr)

        result = eval(expr, {"__builtins__": {}}, safe_funcs)
        return result

    def _to_rad(self, x):
        unit = self.angle_unit.get()
        if unit == "DEG": return math.radians(x)
        if unit == "GRAD": return x * math.pi / 200
        return x

    def _from_rad(self, x):
        unit = self.angle_unit.get()
        if unit == "DEG": return math.degrees(x)
        if unit == "GRAD": return x * 200 / math.pi
        return x

    def _fmt(self, val):
        if isinstance(val, float):
            if val == int(val) and abs(val) < 1e15:
                return str(int(val))
            return f"{val:.10g}"
        return str(val)

    def _show_error(self, msg):
        self.display_var.set(f"ERR: {msg}")
        self.expression = ""
        self.expr_var.set("")

    def _negate(self):
        if self.expression:
            try:
                val = float(self._safe_eval(self.expression))
                self.expression = self._fmt(-val)
            except:
                self.expression = f"-({self.expression})"

    def _percent(self):
        if self.expression:
            try:
                val = float(self._safe_eval(self.expression))
                self.expression = self._fmt(val / 100)
            except:
                pass

    # ─── DISPLAY UPDATE ───────────────────────
    def update_display(self):
        if self.expression:
            self.display_var.set(self.expression[-20:])
            if len(self.expression) > 20:
                self.expr_var.set("..." + self.expression[-40:-20])
        else:
            self.display_var.set("0")
            self.expr_var.set("")

    def _update_mem_lbl(self):
        if self.memory != 0:
            self.mem_lbl.config(text=f"M={self._fmt(self.memory)}")
        else:
            self.mem_lbl.config(text="")

    # ─── ANGLE UNIT ───────────────────────────
    def _set_angle(self, unit):
        self.angle_unit.set(unit)
        self._update_angle_btns()

    def _update_angle_btns(self):
        cur = self.angle_unit.get()
        for unit in ("DEG", "RAD", "GRAD"):
            btn = getattr(self, f"_ang_btn_{unit}", None)
            if btn:
                btn.configure(bg=ACCENT2 if unit == cur else SURFACE,
                              fg=TEXT if unit == cur else SUBTEXT)

    # ─── KEYBOARD HANDLER ─────────────────────
    def _keyboard_handler(self, event):
        key = event.keysym
        char = event.char
        if char in "0123456789.+-*/()":
            self.expression += char
        elif char == "%":
            self.expression += "%"
        elif key == "Return" or key == "KP_Enter":
            self._evaluate(); return
        elif key == "BackSpace":
            self.expression = self.expression[:-1]
        elif key == "Escape":
            self.expression = ""
        elif key == "Delete":
            self.expression = ""
        elif char == "^":
            self.expression += "**"
        self.update_display()


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
