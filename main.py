from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty, ListProperty
from kivy.factory import Factory

from logic import CalculatorEngine, THEMES


class CalculatorApp(App):
    """
    Запуск приложения и связь UI <-> логика.
    """

    # текст на дисплее и строка истории
    display_text = StringProperty("0")
    history_text = StringProperty("")

    # имя текущей темы
    theme_name = StringProperty("dark")

    # цвета текущей темы
    clr_bg = ListProperty()
    clr_panel = ListProperty()
    clr_display_bg = ListProperty()
    clr_display_text = ListProperty()
    clr_title = ListProperty()
    clr_hint = ListProperty()
    clr_btn = ListProperty()
    clr_btn_op = ListProperty()
    clr_btn_special = ListProperty()
    clr_btn_text = ListProperty()
    clr_top_btn = ListProperty()
    clr_side_bg = ListProperty()

    def build(self):
        # движок калькулятора
        self.engine = CalculatorEngine()
        # тема по умолчанию
        self.set_theme("dark")
        # загрузка дизайна из KV-файла
        root = Builder.load_file("ui.kv")
        return root

    # ---- темы / настройки ----

    def set_theme(self, name: str):
        """
        Применить тему (dark / light).
        """
        theme = THEMES.get(name, THEMES["dark"])
        self.theme_name = name

        self.clr_bg = theme["bg"]
        self.clr_panel = theme["panel"]
        self.clr_display_bg = theme["display_bg"]
        self.clr_display_text = theme["display_text"]
        self.clr_title = theme["title"]
        self.clr_hint = theme["hint"]
        self.clr_btn = theme["btn"]
        self.clr_btn_op = theme["btn_op"]
        self.clr_btn_special = theme["btn_special"]
        self.clr_btn_text = theme["btn_text"]
        self.clr_top_btn = theme["top_btn"]
        self.clr_side_bg = theme["side_bg"]

    # ---- обработка UI ----

    def on_button(self, symbol: str):
        """
        Нажатие на любую кнопку калькулятора.
        """
        display, history = self.engine.press(symbol)
        self.display_text = display
        self.history_text = history

    def open_menu(self):
        """
        Открыть боковое меню по кнопке ☰.
        """
        menu = Factory.SideMenu()
        menu.open()

    def open_settings_from_menu(self, menu):
        """
        Вызывается из бокового меню при нажатии "Настройки".
        """
        menu.dismiss()
        if self.root:
            self.root.current = "settings"

    def go_back_to_main(self):
        """
        Кнопка ← на экране настроек.
        """
        if self.root:
            self.root.current = "main"


if __name__ == "__main__":
    CalculatorApp().run()
