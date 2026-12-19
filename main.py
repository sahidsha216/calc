"""Simple Calculator - Kivy app (Android + desktop)."""
import ast
import operator
import re

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
OPERATORS = "+-*/"
MAX_LEN = 40

BG = (0.07, 0.07, 0.09, 1)
NUM_COLOR = (0.17, 0.17, 0.20, 1)
OP_COLOR = (0.95, 0.55, 0.10, 1)
FN_COLOR = (0.30, 0.30, 0.35, 1)
EQ_COLOR = (0.15, 0.65, 0.40, 1)


def _eval(node):
    """Safely evaluate a tiny arithmetic expression (no eval())."""
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if (isinstance(node, ast.Constant)
            and isinstance(node.value, (int, float))
            and not isinstance(node.value, bool)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _eval(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    raise ValueError("unsupported expression")


def calculate(expr):
    value = _eval(ast.parse(expr, mode="eval"))
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("bad result")
        if value == int(value) and abs(value) < 1e15:
            return str(int(value))
        return format(value, ".12g")
    return str(value)


def pretty(expr):
    return expr.replace("*", "\u00d7").replace("/", "\u00f7").replace("-", "\u2212")


class CalculatorApp(App):
    title = "Calculator"

    def build(self):
        Window.clearcolor = BG
        self.expr = ""
        self.just_evaluated = False

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        display = BoxLayout(orientation="vertical", size_hint_y=0.28)
        self.top_label = Label(
            text="", font_size=sp(24), color=(0.7, 0.7, 0.75, 1),
            halign="right", valign="bottom", size_hint_y=0.4)
        self.main_label = Label(
            text="0", font_size=sp(56), color=(1, 1, 1, 1),
            halign="right", valign="middle", size_hint_y=0.6)
        for lbl in (self.top_label, self.main_label):
            lbl.bind(size=self._update_text_size)
        display.add_widget(self.top_label)
        display.add_widget(self.main_label)
        root.add_widget(display)

        rows = [
            ["C", "\u232b", "%", "\u00f7"],
            ["7", "8", "9", "\u00d7"],
            ["4", "5", "6", "\u2212"],
            ["1", "2", "3", "+"],
            ["0", ".", "="],
        ]
        grid = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=0.72)
        for row in rows:
            line = BoxLayout(spacing=dp(8))
            for key in row:
                btn = Button(
                    text=key, font_size=sp(30), background_normal="",
                    background_color=self._color_for(key), color=(1, 1, 1, 1),
                    size_hint_x=2 if key == "0" else 1)
                btn.bind(on_release=self.on_key)
                line.add_widget(btn)
            grid.add_widget(line)
        root.add_widget(grid)
        return root

    @staticmethod
    def _update_text_size(label, size):
        label.text_size = (size[0] - dp(10), size[1])

    @staticmethod
    def _color_for(key):
        if key == "=":
            return EQ_COLOR
        if key in "\u00f7\u00d7\u2212+":
            return OP_COLOR
        if key in ("C", "\u232b", "%"):
            return FN_COLOR
        return NUM_COLOR

    # ---------- logic ----------
    def on_key(self, button):
        key = button.text
        if key.isdigit():
            self._digit(key)
        elif key == ".":
            self._dot()
        elif key in "\u00f7\u00d7\u2212+":
            self._operator({"\u00f7": "/", "\u00d7": "*", "\u2212": "-", "+": "+"}[key])
        elif key == "C":
            self.expr = ""
            self.just_evaluated = False
            self.top_label.text = ""
        elif key == "\u232b":
            self.expr = "" if self.just_evaluated else self.expr[:-1]
            self.just_evaluated = False
            self.top_label.text = ""
        elif key == "%":
            self._percent()
        elif key == "=":
            self._equals()
            return
        self._refresh()

    def _current_number(self):
        return re.split(r"[+\-*/]", self.expr)[-1]

    def _digit(self, d):
        if self.just_evaluated:
            self.expr = ""
            self.just_evaluated = False
            self.top_label.text = ""
        if len(self.expr) >= MAX_LEN:
            return
        if self._current_number() == "0":
            self.expr = self.expr[:-1]
        self.expr += d

    def _dot(self):
        if self.just_evaluated:
            self.expr = ""
            self.just_evaluated = False
            self.top_label.text = ""
        cur = self._current_number()
        if "." in cur or len(self.expr) >= MAX_LEN:
            return
        self.expr += "0." if cur == "" else "."

    def _operator(self, op):
        self.just_evaluated = False
        self.top_label.text = ""
        if self.expr == "":
            if op == "-":
                self.expr = "-"
            return
        if self.expr == "-":
            return
        if self.expr[-1] in OPERATORS:
            self.expr = self.expr[:-1] + op
        elif len(self.expr) < MAX_LEN:
            self.expr += op

    def _percent(self):
        match = re.search(r"(\d+\.?\d*|\.\d+)$", self.expr)
        if not match:
            return
        try:
            value = float(match.group(1)) / 100
        except ValueError:
            return
        self.expr = self.expr[:match.start()] + format(value, ".12g")

    def _preview(self):
        text = self.expr
        while text and text[-1] in OPERATORS + ".":
            text = text[:-1]
        if not text or not any(c in text[1:] for c in OPERATORS):
            return None
        try:
            return calculate(text)
        except Exception:
            return None

    def _equals(self):
        if not self.expr:
            return
        text = self.expr
        while text and text[-1] in OPERATORS + ".":
            text = text[:-1]
        if not text or text == "-":
            return
        try:
            result = calculate(text)
        except ZeroDivisionError:
            self.top_label.text = pretty(text) + " ="
            self.main_label.text = "Can't divide by 0"
            self.main_label.font_size = sp(32)
            self.expr = ""
            self.just_evaluated = False
            return
        except Exception:
            self.main_label.text = "Error"
            self.expr = ""
            self.just_evaluated = False
            return
        self.top_label.text = pretty(text) + " ="
        self.expr = result
        self.just_evaluated = True
        self._refresh(show=result)

    def _refresh(self, show=None):
        if show is None:
            if self.just_evaluated:
                show = self.expr
            else:
                preview = self._preview()
                show = preview if preview is not None else (pretty(self.expr) or "0")
            if not self.just_evaluated:
                self.top_label.text = pretty(self.expr) if self._preview() is not None else ""
        self.main_label.text = pretty(show)
        n = len(self.main_label.text)
        self.main_label.font_size = sp(56 if n <= 9 else 44 if n <= 13 else 32 if n <= 20 else 24)


if __name__ == "__main__":
    CalculatorApp().run()
