import os
import json
from PySide6.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QMenuBar,
    QStatusBar, QFileDialog, QMessageBox, QLabel
)
from PySide6.QtGui import QIcon, QAction, QKeySequence
from PySide6.QtCore import Qt

from core.quest_model import QuestModel
from ui.tab_quest import TabQuest
from ui.tab_npcs import TabNpcs
from ui.tab_tasks import TabTasks
from ui.tab_dialogs import TabDialogs
from ui.tab_rewards import TabRewards
from ui.tab_generate import TabGenerate
from ui.tab_faq import TabFaq


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.model = QuestModel()
        self._current_file: str | None = None
        self._build_ui()
        self._build_menu()
        self._update_title()

    def _build_ui(self):
        self.setWindowTitle("L2 Quest Adder")
        self.setMinimumSize(1050, 720)
        self.resize(1200, 800)

        # ── Tabs ──────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(False)

        self.tab_quest = TabQuest(self.model)
        self.tab_npcs = TabNpcs(self.model)
        self.tab_tasks = TabTasks(self.model)
        self.tab_dialogs = TabDialogs(self.model)
        self.tab_rewards = TabRewards(self.model)
        self.tab_generate = TabGenerate(self.model)
        self.tab_faq = TabFaq()

        self.tabs.addTab(self.tab_quest,    "⚙️  Квест")
        self.tabs.addTab(self.tab_npcs,     "🧑  НПЦ")
        self.tabs.addTab(self.tab_tasks,    "🎯  Задания")
        self.tabs.addTab(self.tab_dialogs,  "💬  Диалоги")
        self.tabs.addTab(self.tab_rewards,  "🏆  Награды")
        self.tabs.addTab(self.tab_generate, "🚀  Генерация")
        self.tabs.addTab(self.tab_faq,      "❓  FAQ")

        self.tabs.currentChanged.connect(self._on_tab_changed)
        self.setCentralWidget(self.tabs)
        # Генерация теперь на индексе 5

        # ── Status bar ────────────────────────────────
        self.status_label = QLabel("Готов к работе.")
        self.statusBar().addWidget(self.status_label)

    def _build_menu(self):
        mb = self.menuBar()

        # ── File ──────────────────────────────────────
        file_menu = mb.addMenu("Файл")

        act_new = QAction("🆕 Новый квест", self)
        act_new.setShortcut(QKeySequence.New)
        act_new.triggered.connect(self._new_quest)
        file_menu.addAction(act_new)

        act_open = QAction("📂 Открыть...", self)
        act_open.setShortcut(QKeySequence.Open)
        act_open.triggered.connect(self._open_quest)
        file_menu.addAction(act_open)

        file_menu.addSeparator()

        act_save = QAction("💾 Сохранить", self)
        act_save.setShortcut(QKeySequence.Save)
        act_save.triggered.connect(self._save_quest)
        file_menu.addAction(act_save)

        act_save_as = QAction("💾 Сохранить как...", self)
        act_save_as.setShortcut(QKeySequence("Ctrl+Shift+S"))
        act_save_as.triggered.connect(self._save_quest_as)
        file_menu.addAction(act_save_as)

        file_menu.addSeparator()

        act_exit = QAction("🚪 Выход", self)
        act_exit.setShortcut(QKeySequence.Quit)
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_exit)

        # ── Generate ──────────────────────────────────
        gen_menu = mb.addMenu("Генерация")

        act_preview = QAction("🔄 Обновить превью", self)
        act_preview.setShortcut(QKeySequence("F5"))
        act_preview.triggered.connect(self._refresh_preview)
        gen_menu.addAction(act_preview)

        act_gen = QAction("⚡ Сгенерировать файлы", self)
        act_gen.setShortcut(QKeySequence("Ctrl+G"))
        act_gen.triggered.connect(self._generate)
        gen_menu.addAction(act_gen)

        # ── Help ──────────────────────────────────────
        help_menu = mb.addMenu("Справка")

        act_faq = QAction("❓ FAQ", self)
        act_faq.triggered.connect(lambda: self.tabs.setCurrentIndex(5))
        help_menu.addAction(act_faq)

        act_about = QAction("ℹ️ О программе", self)
        act_about.triggered.connect(self._show_about)
        help_menu.addAction(act_about)

    # ── Tab switch — сохраняем данные текущей вкладки ─
    def _on_tab_changed(self, idx: int):
        self._save_all_tabs()
        # При открытии вкладки генерации — обновляем превью (индекс 5 после добавления Задания)
        if idx == 5:
            self.tab_generate.refresh_preview()

    # ── Model sync ────────────────────────────────────
    def _save_all_tabs(self):
        self.tab_quest.save_to_model()
        self.tab_npcs.save_to_model()
        self.tab_tasks.save_to_model()
        self.tab_dialogs.save_to_model()
        self.tab_rewards.save_to_model()

    def _load_all_tabs(self):
        self.tab_quest.load_from_model()
        self.tab_npcs.load_from_model()
        self.tab_tasks.load_from_model()
        self.tab_dialogs.load_from_model()
        self.tab_rewards.load_from_model()
        self.tab_generate.refresh_preview()

    # ── File operations ───────────────────────────────
    def _new_quest(self):
        reply = QMessageBox.question(
            self, "Новый квест",
            "Создать новый квест? Несохранённые изменения будут потеряны.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.model = QuestModel()
            self.tab_quest.model = self.model
            self.tab_npcs.model = self.model
            self.tab_tasks.model = self.model
            self.tab_dialogs.model = self.model
            self.tab_rewards.model = self.model
            self.tab_generate.model = self.model
            self._current_file = None
            self._load_all_tabs()
            self._update_title()
            self.status_label.setText("Создан новый квест.")

    def _open_quest(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Открыть квест", "", "Quest Files (*.l2quest);;JSON Files (*.json);;All Files (*)"
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            new_model = QuestModel.from_dict(data)
            self.model = new_model
            self.tab_quest.model = self.model
            self.tab_npcs.model = self.model
            self.tab_tasks.model = self.model
            self.tab_dialogs.model = self.model
            self.tab_rewards.model = self.model
            self.tab_generate.model = self.model
            self._current_file = path
            self._load_all_tabs()
            self._update_title()
            self.status_label.setText(f"Открыт: {os.path.basename(path)}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")

    def _save_quest(self):
        if self._current_file:
            self._write_file(self._current_file)
        else:
            self._save_quest_as()

    def _save_quest_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить квест", "", "Quest Files (*.l2quest);;JSON Files (*.json)"
        )
        if path:
            self._write_file(path)

    def _write_file(self, path: str):
        try:
            self._save_all_tabs()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.model.to_dict(), f, indent=2, ensure_ascii=False)
            self._current_file = path
            self._update_title()
            self.status_label.setText(f"Сохранено: {os.path.basename(path)}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить:\n{e}")

    def _refresh_preview(self):
        self._save_all_tabs()
        self.tab_generate.refresh_preview()
        self.tabs.setCurrentIndex(4)
        self.status_label.setText("Превью обновлено.")

    def _generate(self):
        self._save_all_tabs()
        self.tabs.setCurrentIndex(4)
        self.tab_generate._generate()

    def _update_title(self):
        name = self.model.get_class_name()
        file_part = f" — {os.path.basename(self._current_file)}" if self._current_file else ""
        self.setWindowTitle(f"L2 Quest Adder  |  {name}{file_part}")

    def _show_about(self):
        QMessageBox.about(
            self, "О программе",
            "<b>L2 Quest Adder</b><br>"
            "Инструмент для создания квестов для L2 серверов<br><br>"
            "Версия: 1.0.0<br>"
            "Поддерживает: L2Shrine / L2Pride совместимые сборки<br><br>"
            "Генерирует: .java + .htm файлы"
        )

    def closeEvent(self, event):
        self._save_all_tabs()
        event.accept()

