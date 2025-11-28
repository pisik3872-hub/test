import math

# Палитры двух серых тем
THEMES = {
    "dark": {
        "bg":        [0.05, 0.06, 0.10, 1],
        "panel":     [0.06, 0.07, 0.11, 1],
        "display_bg": [0.06, 0.07, 0.11, 1],
        "display_text": [0.95, 0.97, 1.0, 1],
        "title":     [0.95, 0.97, 1.0, 1],
        "hint":      [0.60, 0.68, 0.78, 1],
        "btn":       [0.12, 0.13, 0.18, 1],
        "btn_op":    [0.18, 0.19, 0.24, 1],
        "btn_special": [0.10, 0.11, 0.16, 1],
        "btn_text":  [0.95, 0.97, 1.0, 1],
        "top_btn":   [0.09, 0.10, 0.15, 1],
        "side_bg":   [0.07, 0.08, 0.13, 1],
    },
    "light": {
        "bg":        [0.94, 0.95, 0.97, 1],
        "panel":     [0.96, 0.97, 0.99, 1],
        "display_bg": [0.98, 0.99, 1.0, 1],
        "display_text": [0.08, 0.09, 0.13, 1],
        "title":     [0.08, 0.09, 0.13, 1],
        "hint":      [0.44, 0.47, 0.55, 1],
        "btn":       [0.90, 0.92, 0.95, 1],
        "btn_op":    [0.82, 0.84, 0.88, 1],
        "btn_special": [0.88, 0.90, 0.94, 1],
        "btn_text":  [0.07, 0.08, 0.12, 1],
        "top_btn":   [0.90, 0.92, 0.96, 1],
        "side_bg":   [0.93, 0.94, 0.97, 1],
    }
}


class CalculatorEngine:
    """
    Чистая логика калькулятора (без UI).
    """

    def __init__(self):
        self.reset_all()

    # ===== базовые штуки =====

    def reset_all(self):
        self.expression = ""   # строка "12+"
        self.current = "0"     # текущий ввод
        self.memory = 0.0
        self.last_result = None

    def _safe_float(self, s: str):
        try:
            return float(s.replace(",", "."))
        except Exception:
            return None

    def _format_number(self, x):
        if x is None:
            return "0"
        if isinstance(x, float) and x.is_integer():
            return str(int(x))
        return f"{x}"

    def _update_display(self):
        return self.current, self.expression

    # ===== главный обработчик кнопок =====

    def press(self, key: str):
        if key in "0123456789":
            self._digit(key)
        elif key == ".":
            self._dot()
        elif key in "+-*/×":
            self._operator(key)
        elif key == "=":
            self._equal()
        elif key == "C":
            self.reset_all()
        elif key == "CE":
            self.current = "0"
        elif key == "⌫":
            self._backspace()
        elif key == "±":
            self._sign()
        elif key == "√x":
            self._unary("sqrt")
        elif key == "x²":
            self._unary("square")
        elif key == "1/x":
            self._unary("inv")
        elif key == "%":
            self._percent()
        elif key == "MC":
            self.memory = 0.0
        elif key == "MR":
            self.current = self._format_number(self.memory)
        elif key == "M+":
            val = self._safe_float(self.current)
            if val is not None:
                self.memory += val
        elif key == "M-":
            val = self._safe_float(self.current)
            if val is not None:
                self.memory -= val

        return self._update_display()

    # ===== конкретные действия =====

    def _digit(self, d: str):
        if self.current in ("0", "Ошибка"):
            self.current = d
        else:
            self.current += d

    def _dot(self):
        if "." not in self.current:
            if not self.current or self.current == "Ошибка":
                self.current = "0."
            else:
                self.current += "."

    def _operator(self, op: str):
        # если до этого был '=', начинаем новое выражение
        if self.expression.endswith(" ="):
            self.expression = ""
        # заменяем последний оператор
        if self.expression and self.expression[-1] in "+-*/×" and (self.current in ("0", "")):
            self.expression = self.expression[:-1] + op
            return

        if self.current and self.current != "Ошибка":
            if self.expression:
                self.expression += self.current
            else:
                self.expression = self.current

        if self.expression and self.expression[-1] not in "+-*/×":
            self.expression += op

        self.current = "0"

    def _eval_expr(self, expr: str):
        # заменяем × на * для eval
        expr = expr.replace("×", "*")
        allowed = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
        return eval(expr, {"__builtins__": {}}, allowed)

    def _equal(self):
        if not self.expression and self.current:
            return

        expr = self.expression or ""
        if self.current and self.current != "Ошибка":
            expr += self.current

        if not expr:
            return

        try:
            res = self._eval_expr(expr)
            if isinstance(res, complex):
                raise ValueError
            self.last_result = res
            self.current = self._format_number(res)
            self.expression = expr + " ="
        except Exception:
            self.current = "Ошибка"
            self.expression = ""

    def _backspace(self):
        if not self.current or self.current in ("0", "Ошибка"):
            self.current = "0"
        else:
            self.current = self.current[:-1] or "0"

    def _sign(self):
        val = self._safe_float(self.current)
        if val is None:
            return
        val = -val
        self.current = self._format_number(val)

    def _unary(self, kind: str):
        val = self._safe_float(self.current)
        if val is None:
            return
        try:
            if kind == "sqrt":
                if val < 0:
                    raise ValueError
                res = math.sqrt(val)
            elif kind == "square":
                res = val * val
            elif kind == "inv":
                if val == 0:
                    raise ZeroDivisionError
                res = 1.0 / val
            else:
                return
            self.current = self._format_number(res)
        except Exception:
            self.current = "Ошибка"
            self.expression = ""

    def _percent(self):
        # X op Y  →  Y% = X * Y / 100
        if not self.expression or not self.current or self.current == "Ошибка":
            return

        base_expr = self.expression.rstrip("+-*/×")
        op = self.expression[len(base_expr):]
        if not op:
            return

        base_val = self._safe_float(base_expr)
        percent_val = self._safe_float(self.current)
        if base_val is None or percent_val is None:
            return

        value = base_val * percent_val / 100.0
        self.current = self._format_number(value)
