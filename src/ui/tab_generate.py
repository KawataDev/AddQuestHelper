import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QPushButton, QLineEdit, QFileDialog, QTabWidget,
    QTextEdit, QMessageBox, QProgressBar
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from core.quest_model import QuestModel
from core.java_generator import generate_java
from core.html_generator import get_all_files


class TabGenerate(QWidget):
    """Вкладка: Превью и генерация файлов."""

    def __init__(self, model: QuestModel):
        super().__init__()
        self.model = model
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("🚀  Генерация файлов")
        title.setObjectName("label_title")
        root.addWidget(title)

        # ── Папка вывода ───────────────────────────────
        grp_out = QGroupBox("Папка для сохранения")
        hout = QHBoxLayout(grp_out)

        self.edit_out = QLineEdit()
        self.edit_out.setPlaceholderText("Выберите папку куда сохранить файлы...")
        hout.addWidget(self.edit_out)

        btn_browse = QPushButton("📁 Обзор")
        btn_browse.clicked.connect(self._browse)
        hout.addWidget(btn_browse)

        root.addWidget(grp_out)

        # ── Превью ─────────────────────────────────────
        grp_prev = QGroupBox("Предпросмотр")
        pv = QVBoxLayout(grp_prev)

        btn_refresh = QPushButton("🔄 Обновить превью")
        btn_refresh.clicked.connect(self.refresh_preview)
        pv.addWidget(btn_refresh)

        self.preview_tabs = QTabWidget()
        self.preview_tabs.setDocumentMode(True)

        mono_font = QFont("Cascadia Code, Consolas, Courier New")
        mono_font.setPointSize(11)

        self.java_preview = QTextEdit()
        self.java_preview.setReadOnly(True)
        self.java_preview.setFont(mono_font)
        self.java_preview.setLineWrapMode(QTextEdit.NoWrap)
        self.preview_tabs.addTab(self.java_preview, "📄 .java")

        self.html_preview_widget = QWidget()
        self.html_preview_layout = QVBoxLayout(self.html_preview_widget)
        self.html_preview_layout.setContentsMargins(0, 0, 0, 0)
        self.html_preview_tabs = QTabWidget()
        self.html_preview_layout.addWidget(self.html_preview_tabs)
        self.preview_tabs.addTab(self.html_preview_widget, "🌐 .htm файлы")

        pv.addWidget(self.preview_tabs)
        root.addWidget(grp_prev)

        # ── Кнопка генерации ───────────────────────────
        gen_row = QHBoxLayout()
        self.btn_generate = QPushButton("⚡  СГЕНЕРИРОВАТЬ ФАЙЛЫ")
        self.btn_generate.setObjectName("btn_success")
        self.btn_generate.clicked.connect(self._generate)
        gen_row.addStretch()
        gen_row.addWidget(self.btn_generate)
        gen_row.addStretch()
        root.addLayout(gen_row)

        # ── Лог ────────────────────────────────────────
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(120)
        self.log.setFont(mono_font)
        self.log.setPlaceholderText("Здесь появится лог генерации...")
        root.addWidget(self.log)

    # ── Handlers ──────────────────────────────────────
    def _browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку для сохранения")
        if folder:
            self.edit_out.setText(folder)

    def refresh_preview(self):
        """Обновить превью Java и HTML файлов."""
        try:
            java_code = generate_java(self.model)
            self.java_preview.setPlainText(java_code)

            # HTML превью
            self.html_preview_tabs.clear()
            html_files = get_all_files(self.model)
            mono_font = QFont("Cascadia Code, Consolas, Courier New")
            mono_font.setPointSize(10)
            if html_files:
                for fname, content in html_files.items():
                    t = QTextEdit()
                    t.setReadOnly(True)
                    t.setFont(mono_font)
                    t.setPlainText(content)
                    self.html_preview_tabs.addTab(t, fname)
            else:
                empty = QTextEdit()
                empty.setReadOnly(True)
                empty.setPlainText("-- Нет диалоговых страниц. Добавь их во вкладке Диалоги --")
                self.html_preview_tabs.addTab(empty, "нет файлов")

        except Exception as e:
            self.java_preview.setPlainText(f"Ошибка генерации:\n{e}")

    def _generate(self):
        out_dir = self.edit_out.text().strip()
        if not out_dir:
            QMessageBox.warning(self, "Нет папки", "Укажите папку для сохранения файлов!")
            return

        self.log.clear()
        errors = []

        try:
            cn = self.model.get_class_name()

            # ── Java файл ──────────────────────────────
            java_dir = os.path.join(out_dir, "scripts", "quests")
            os.makedirs(java_dir, exist_ok=True)
            java_path = os.path.join(java_dir, f"{cn}.java")

            java_code = generate_java(self.model)
            with open(java_path, "w", encoding="utf-8") as f:
                f.write(java_code)
            self._log(f"✅ {java_path}")

            # ── HTML файлы (EN + RU) ───────────────────
            html_files = get_all_files(self.model)
            for lang in ("en", "ru"):
                html_dir = os.path.join(out_dir, "html", lang, "quests", cn)
                os.makedirs(html_dir, exist_ok=True)
                for fname, content in html_files.items():
                    fpath = os.path.join(html_dir, fname)
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.write(content)
                    self._log(f"✅ {fpath}")

            if not html_files:
                self._log("⚠️  Диалоговых страниц нет — HTML файлы не созданы.")

            self._log("")
            self._log("🎉 Готово! Скопируй папки scripts/ и html/ на свой сервер:")
            self._log(f"   server/dist/gameserver/data/scripts/")
            self._log(f"   server/dist/gameserver/data/html/")
            self._log("")
            self._log("📌 Не забудь:")
            self._log("   1. Прописать квест в NPCString.dat (для названия в диалоге)")
            self._log("   2. Прописать квест в QuestName.dat (для журнала квестов)")
            self._log("   3. Перекомпилировать сервер или перезагрузить скрипты")

            QMessageBox.information(
                self, "Успех!",
                f"Файлы успешно сгенерированы!\n\n"
                f"Java: scripts/quests/{cn}.java\n"
                f"HTML: html/en+ru/quests/{cn}/\n\n"
                f"Смотри вкладку лога для подробностей."
            )

        except Exception as e:
            self._log(f"❌ Ошибка: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка при генерации:\n{e}")

    def _log(self, msg: str):
        self.log.append(msg)

    # ── Sync model ────────────────────────────────────
    def load_from_model(self):
        self.refresh_preview()

    def save_to_model(self):
        pass  # нет данных для сохранения


