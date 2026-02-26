import tkinter as tk
import math


class Calculator:
    INITIAL_W = 480
    INITIAL_H = 620
    MIN_W     = 320
    MIN_H     = 440

    def __init__(self, root):
        self.root = root
        self.root.title("Számológép")
        self.root.configure(bg="#1e1e1e")
        self.root.resizable(True, True)
        self.root.minsize(self.MIN_W, self.MIN_H)
        self.root.geometry(f"{self.INITIAL_W}x{self.INITIAL_H}")

        self.expression = ""
        self.new_number  = True

        self._build_ui()
        self.root.bind("<Key>", self._on_key)
        self.root.bind("<Configure>", self._on_resize)
        self._last_w = self.INITIAL_W
        self._last_h = self.INITIAL_H

    # ── UI építés ─────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.root.rowconfigure(0, weight=0)   # display: fix arány
        self.root.rowconfigure(1, weight=1)   # gombok: rugalmas
        self.root.columnconfigure(0, weight=1)

        self._build_display()
        self._build_buttons()

    def _build_display(self):
        self.disp_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.disp_frame.grid(row=0, column=0, sticky="nsew", padx=12, pady=(12, 4))
        self.disp_frame.columnconfigure(0, weight=1)

        self.history_var = tk.StringVar(value="")
        self.history_lbl = tk.Label(
            self.disp_frame, textvariable=self.history_var,
            font=("Segoe UI", 12), fg="#888", bg="#1e1e1e", anchor="e"
        )
        self.history_lbl.grid(row=0, column=0, sticky="ew")

        self.display_var = tk.StringVar(value="0")
        self.display_lbl = tk.Label(
            self.disp_frame, textvariable=self.display_var,
            font=("Segoe UI", 38, "bold"), fg="white", bg="#1e1e1e", anchor="e"
        )
        self.display_lbl.grid(row=1, column=0, sticky="ew")

    def _build_buttons(self):
        self.btn_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.btn_frame.grid(row=1, column=0, sticky="nsew", padx=6, pady=6)

        COLS = 4
        ROWS = 6
        for c in range(COLS):
            self.btn_frame.columnconfigure(c, weight=1)
        for r in range(ROWS):
            self.btn_frame.rowconfigure(r, weight=1)

        layout = [
            [("%",   self._percent,              "#3a3a3a"),
             ("CE",  self._clear_entry,          "#3a3a3a"),
             ("C",   self._clear,                "#3a3a3a"),
             ("⌫",   self._backspace,            "#3a3a3a")],

            [("1/x", self._reciprocal,           "#3a3a3a"),
             ("x²",  self._square,               "#3a3a3a"),
             ("√x",  self._sqrt,                 "#3a3a3a"),
             ("÷",   lambda: self._op("/"),       "#e6960a")],

            [("7",   lambda: self._num("7"),      "#2d2d2d"),
             ("8",   lambda: self._num("8"),      "#2d2d2d"),
             ("9",   lambda: self._num("9"),      "#2d2d2d"),
             ("×",   lambda: self._op("*"),       "#e6960a")],

            [("4",   lambda: self._num("4"),      "#2d2d2d"),
             ("5",   lambda: self._num("5"),      "#2d2d2d"),
             ("6",   lambda: self._num("6"),      "#2d2d2d"),
             ("−",   lambda: self._op("-"),       "#e6960a")],

            [("1",   lambda: self._num("1"),      "#2d2d2d"),
             ("2",   lambda: self._num("2"),      "#2d2d2d"),
             ("3",   lambda: self._num("3"),      "#2d2d2d"),
             ("+",   lambda: self._op("+"),       "#e6960a")],

            [("+/−", self._negate,               "#2d2d2d"),
             ("0",   lambda: self._num("0"),      "#2d2d2d"),
             (",",   self._dot,                   "#2d2d2d"),
             ("=",   self._equals,               "#0078d4")],
        ]

        self.buttons = []
        for r, row in enumerate(layout):
            row_btns = []
            for c, (label, cmd, color) in enumerate(row):
                btn = tk.Button(
                    self.btn_frame, text=label, command=cmd,
                    font=("Segoe UI", 15), fg="white", bg=color,
                    activebackground=self._lighten(color),
                    activeforeground="white",
                    relief="flat", bd=0,
                    cursor="hand2"
                )
                btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
                row_btns.append(btn)
            self.buttons.append(row_btns)

    # ── Dinamikus átméretezés ─────────────────────────────────────────────────

    def _on_resize(self, event):
        if event.widget is not self.root:
            return
        w, h = event.width, event.height
        if w == self._last_w and h == self._last_h:
            return
        self._last_w, self._last_h = w, h

        # Gomb betűméret: arányos a kisebb dimenzióval
        btn_font_size  = max(9,  int(min(w, h) / 28))
        disp_font_size = max(18, int(w / 11))
        hist_font_size = max(9,  int(w / 38))

        self.display_lbl.configure(font=("Segoe UI", disp_font_size, "bold"))
        self.history_lbl.configure(font=("Segoe UI", hist_font_size))

        for row in self.buttons:
            for btn in row:
                btn.configure(font=("Segoe UI", btn_font_size))

    # ── Segédek ───────────────────────────────────────────────────────────────

    def _lighten(self, hex_color):
        r = min(255, int(hex_color[1:3], 16) + 30)
        g = min(255, int(hex_color[3:5], 16) + 30)
        b = min(255, int(hex_color[5:7], 16) + 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _get_display(self):
        return self.display_var.get().replace(",", ".")

    def _set_display(self, value):
        text = str(value).replace(".", ",")
        if text.endswith(",0"):
            text = text[:-2]
        self.display_var.set(text)

    # ── Szám & operátor logika ────────────────────────────────────────────────

    def _num(self, digit):
        current = self._get_display()
        if self.new_number or current == "0":
            self._set_display(digit)
            self.new_number = False
        else:
            if len(current.replace("-", "").replace(".", "")) < 15:
                self._set_display(current + digit)

    def _dot(self):
        current = self._get_display()
        if self.new_number:
            self._set_display("0,")
            self.new_number = False
        elif "." not in current:
            self._set_display(current + ",")

    def _op(self, operator):
        symbols = {"+": "+", "-": "−", "*": "×", "/": "÷"}
        current = self._get_display()
        if self.expression and self.new_number:
            self.expression = self.expression[:-3] + f" {symbols[operator]} "
            self.history_var.set(self.expression)
            return
        self.expression += current + f" {symbols[operator]} "
        self.history_var.set(self.expression)
        self.new_number = True

    def _equals(self):
        current = self._get_display()
        expr = self.expression + current
        self.history_var.set(expr + " =")
        try:
            raw    = expr.replace("÷", "/").replace("×", "*").replace("−", "-").replace(",", ".")
            result = eval(raw)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self._set_display(result)
        except ZeroDivisionError:
            self.display_var.set("Nullával nem oszthatunk")
        except Exception:
            self.display_var.set("Hiba")
        self.expression = ""
        self.new_number  = True

    def _clear(self):
        self.display_var.set("0")
        self.history_var.set("")
        self.expression = ""
        self.new_number  = True

    def _clear_entry(self):
        self.display_var.set("0")
        self.new_number = True

    def _backspace(self):
        if self.new_number:
            return
        current = self._get_display()
        new = current[:-1]
        self._set_display(new if new and new != "-" else "0")
        if not new or new == "-":
            self.new_number = True

    def _negate(self):
        val = float(self._get_display())
        self._set_display(-val)

    def _percent(self):
        val = float(self._get_display())
        self._set_display(val / 100)
        self.new_number = True

    def _reciprocal(self):
        val = float(self._get_display())
        if val == 0:
            self.display_var.set("Nullával nem oszthatunk")
            self.new_number = True
            return
        self._set_display(1 / val)
        self.new_number = True

    def _square(self):
        val = float(self._get_display())
        self._set_display(val ** 2)
        self.new_number = True

    def _sqrt(self):
        val = float(self._get_display())
        if val < 0:
            self.display_var.set("Érvénytelen bemenet")
            self.new_number = True
            return
        self._set_display(math.sqrt(val))
        self.new_number = True

    # ── Billentyűzet ──────────────────────────────────────────────────────────

    def _on_key(self, event):
        key = event.char
        if key.isdigit():
            self._num(key)
        elif key in ("+", "-", "*", "/"):
            self._op(key)
        elif key in (".", ","):
            self._dot()
        elif key in ("\r", "="):
            self._equals()
        elif key == "\x08":
            self._backspace()
        elif event.keysym == "Escape":
            self._clear()


if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()
