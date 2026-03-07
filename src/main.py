import sys
import os

# ── Путь к ресурсам (работает и в dev, и в .exe) ──────
def resource_path(relative: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)

# ── Добавляем src/ в sys.path для импортов ─────────────
src_dir = os.path.dirname(os.path.abspath(__file__))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt

from ui.main_window import MainWindow
from ui.styles import DARK_STYLE


def main():
    # Высокое DPI (для 4K экранов)
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("L2 Quest Adder")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("L2QuestAdder")

    # ── Тёмная тема ────────────────────────────────────
    app.setStyleSheet(DARK_STYLE)

    # ── Иконка (файл + панель задач + .exe) ──────────
    icon_path = resource_path(os.path.join("assets", "icon.ico"))
    if not os.path.exists(icon_path):
        # Генерируем иконку на лету если её нет
        try:
            assets_dir = os.path.join(src_dir, "assets")
            sys.path.insert(0, assets_dir)
            from create_icon import create_icon
            icon_path = create_icon()
        except Exception as e:
            print(f"Иконка не создана: {e}")

    if os.path.exists(icon_path):
        icon = QIcon(icon_path)
        app.setWindowIcon(icon)

    # ── Главное окно ───────────────────────────────────
    window = MainWindow()
    if os.path.exists(icon_path):
        window.setWindowIcon(QIcon(icon_path))
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()


