from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QGroupBox, QLabel, QLineEdit, QTextEdit, QPushButton,
    QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QDialog, QFormLayout,
    QComboBox, QDialogButtonBox, QMessageBox
)
from PySide6.QtCore import Qt
from core.quest_model import QuestModel, DialogPage, Button


class ButtonDialog(QDialog):
    """Диалог для добавления/редактирования кнопки."""

    ACTION_LABELS = {
        "accept":    "Принять квест",
        "goto":      "Перейти на страницу",
        "custom":    "Кастомный ивент",
        "next_cond": "Следующий этап (next_cond)",
        "close":     "Закрыть диалог",
    }

    def __init__(self, parent=None, button: Button = None):
        super().__init__(parent)
        self.setWindowTitle("Кнопка")
        self.setMinimumWidth(380)
        self._build_ui(button)

    def _build_ui(self, button: Button):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.edit_text = QLineEdit(button.text if button else "Принять квест")
        form.addRow("Текст кнопки:", self.edit_text)

        self.combo_action = QComboBox()
        for key, label in self.ACTION_LABELS.items():
            self.combo_action.addItem(label, key)
        if button:
            idx = self.combo_action.findData(button.action_type)
            if idx >= 0:
                self.combo_action.setCurrentIndex(idx)
        form.addRow("Действие:", self.combo_action)

        self.edit_value = QLineEdit(button.action_value if button else "")
        self.edit_value.setPlaceholderText("имя файла или ивента (если нужно)")
        form.addRow("Значение:", self.edit_value)

        hint = QLabel(
            "<span style='color:#6c7086;font-size:11px;'>"
            "• <b>Принять квест</b> — quest_accept<br>"
            "• <b>Перейти</b> — укажи имя файла без .htm (напр. npc_q10600_02)<br>"
            "• <b>Кастомный</b> — любое имя ивента, обработай в onEvent<br>"
            "• <b>next_cond</b> — переход к следующему условию диалога"
            "</span>"
        )
        hint.setTextFormat(Qt.RichText)
        hint.setWordWrap(True)

        self.combo_action.currentIndexChanged.connect(self._on_action_changed)
        self._on_action_changed()

        layout.addLayout(form)
        layout.addWidget(hint)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _on_action_changed(self):
        action = self.combo_action.currentData()
        needs_value = action in ("goto", "custom", "next_cond")
        self.edit_value.setEnabled(needs_value)
        if not needs_value:
            self.edit_value.clear()

    def get_button(self) -> Button:
        return Button(
            text=self.edit_text.text().strip() or "Кнопка",
            action_type=self.combo_action.currentData(),
            action_value=self.edit_value.text().strip(),
        )


class TabDialogs(QWidget):
    """Вкладка: Редактор диалоговых страниц."""

    def __init__(self, model: QuestModel):
        super().__init__()
        self.model = model
        self._current_page_idx = -1
        self._build_ui()
        self.load_from_model()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)

        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        # ── Левая панель: список страниц ──────────────
        left = QWidget()
        left.setMinimumWidth(220)
        left.setMaximumWidth(280)
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 8, 0)

        lbl = QLabel("💬  Страницы диалогов")
        lbl.setObjectName("label_title")
        lv.addWidget(lbl)

        self.page_list = QListWidget()
        self.page_list.currentRowChanged.connect(self._on_page_select)
        lv.addWidget(self.page_list)

        btn_row = QHBoxLayout()
        btn_add = QPushButton("➕ Добавить")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_page)

        btn_rem = QPushButton("🗑")
        btn_rem.setObjectName("btn_danger")
        btn_rem.setFixedWidth(36)
        btn_rem.clicked.connect(self._remove_page)

        btn_up = QPushButton("▲")
        btn_up.setFixedWidth(36)
        btn_up.clicked.connect(self._move_up)

        btn_dn = QPushButton("▼")
        btn_dn.setFixedWidth(36)
        btn_dn.clicked.connect(self._move_down)

        btn_row.addWidget(btn_add)
        btn_row.addWidget(btn_rem)
        btn_row.addWidget(btn_up)
        btn_row.addWidget(btn_dn)
        lv.addLayout(btn_row)

        hint_pages = QLabel(
            "<span style='color:#6c7086;font-size:11px;'>"
            "Страница 1 → cond 0 (не взят)<br>"
            "Страница 2 → cond 1 (принят)<br>"
            "Страница 3 → cond 2, и т.д."
            "</span>"
        )
        hint_pages.setTextFormat(Qt.RichText)
        hint_pages.setWordWrap(True)
        lv.addWidget(hint_pages)

        splitter.addWidget(left)

        # ── Правая панель: редактор страницы ──────────
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(8, 0, 0, 0)
        rv.setSpacing(10)

        # Имя файла
        fn_row = QHBoxLayout()
        fn_row.addWidget(QLabel("Имя файла (.htm):"))
        self.edit_filename = QLineEdit()
        self.edit_filename.setPlaceholderText("npc_q10600_01")
        self.edit_filename.setToolTip(
            "Имя файла без расширения (напр. npc_q10600_01).\n"
            "HTML-файл будет создан как: html/en/quests/QUEST_NAME/npc_q10600_01.htm"
        )
        fn_row.addWidget(self.edit_filename)
        rv.addLayout(fn_row)

        # Текст диалога
        rv.addWidget(QLabel("Текст диалога:"))
        self.edit_content = QTextEdit()
        self.edit_content.setPlaceholderText(
            "Введите текст диалога...\n"
            "Перенос строки → <br> в HTML.\n"
            "HTML-теги поддерживаются: <font color='LEVEL'>текст</font>"
        )
        self.edit_content.setMinimumHeight(180)
        rv.addWidget(self.edit_content)

        # Кнопки диалога
        btn_grp = QGroupBox("Кнопки в диалоге")
        bg = QVBoxLayout(btn_grp)

        self.btn_table = QTableWidget(0, 3)
        self.btn_table.setHorizontalHeaderLabels(["Текст кнопки", "Действие", "Значение"])
        self.btn_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.btn_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.btn_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.btn_table.setFixedHeight(140)
        bg.addWidget(self.btn_table)

        btn_btn_row = QHBoxLayout()
        btn_add_btn = QPushButton("➕ Добавить кнопку")
        btn_add_btn.clicked.connect(self._add_button)
        btn_edit_btn = QPushButton("✏️ Изменить")
        btn_edit_btn.clicked.connect(self._edit_button)
        btn_rem_btn = QPushButton("🗑 Удалить")
        btn_rem_btn.setObjectName("btn_danger")
        btn_rem_btn.clicked.connect(self._remove_button)
        btn_btn_row.addWidget(btn_add_btn)
        btn_btn_row.addWidget(btn_edit_btn)
        btn_btn_row.addWidget(btn_rem_btn)
        btn_btn_row.addStretch()
        bg.addLayout(btn_btn_row)

        rv.addWidget(btn_grp)

        # Сохранить страницу
        btn_save_page = QPushButton("💾  Сохранить страницу")
        btn_save_page.setObjectName("btn_primary")
        btn_save_page.clicked.connect(self._save_current_page)
        rv.addWidget(btn_save_page)

        splitter.addWidget(right)
        splitter.setSizes([240, 600])

        # Деактивируем правую панель когда нет страниц
        self._set_editor_enabled(False)

    def _set_editor_enabled(self, enabled: bool):
        self.edit_filename.setEnabled(enabled)
        self.edit_content.setEnabled(enabled)
        self.btn_table.setEnabled(enabled)

    # ── Page handlers ─────────────────────────────────
    def _add_page(self):
        idx = len(self.model.pages)
        page = DialogPage(
            file_name=self.model.get_default_page_name(idx),
            content="",
            buttons=[]
        )
        self.model.pages.append(page)
        item = QListWidgetItem(f"Стр.{idx + 1}  [{page.file_name}.htm]")
        self.page_list.addItem(item)
        self.page_list.setCurrentRow(idx)
        self._set_editor_enabled(True)

    def _remove_page(self):
        row = self.page_list.currentRow()
        if row < 0:
            return
        self.model.pages.pop(row)
        self.page_list.takeItem(row)
        self._refresh_page_list()
        self._current_page_idx = -1
        self._clear_editor()
        if self.model.pages:
            self.page_list.setCurrentRow(min(row, len(self.model.pages) - 1))
        else:
            self._set_editor_enabled(False)

    def _move_up(self):
        row = self.page_list.currentRow()
        if row > 0:
            self.model.pages[row], self.model.pages[row - 1] = \
                self.model.pages[row - 1], self.model.pages[row]
            self._refresh_page_list()
            self.page_list.setCurrentRow(row - 1)

    def _move_down(self):
        row = self.page_list.currentRow()
        if 0 <= row < len(self.model.pages) - 1:
            self.model.pages[row], self.model.pages[row + 1] = \
                self.model.pages[row + 1], self.model.pages[row]
            self._refresh_page_list()
            self.page_list.setCurrentRow(row + 1)

    def _refresh_page_list(self):
        self.page_list.clear()
        for i, p in enumerate(self.model.pages):
            self.page_list.addItem(f"Стр.{i + 1}  [{p.file_name}.htm]")

    def _on_page_select(self, row: int):
        if self._current_page_idx >= 0 and \
                self._current_page_idx < len(self.model.pages):
            self._save_current_page(silent=True)

        self._current_page_idx = row
        if row < 0 or row >= len(self.model.pages):
            self._clear_editor()
            return

        page = self.model.pages[row]
        self.edit_filename.setText(page.file_name)
        self.edit_content.setPlainText(page.content)
        self._refresh_btn_table(page.buttons)
        self._set_editor_enabled(True)

    def _clear_editor(self):
        self.edit_filename.clear()
        self.edit_content.clear()
        self.btn_table.setRowCount(0)

    def _save_current_page(self, silent: bool = False):
        idx = self._current_page_idx
        if idx < 0 or idx >= len(self.model.pages):
            return
        page = self.model.pages[idx]
        page.file_name = self.edit_filename.text().strip().replace(".htm", "")
        page.content = self.edit_content.toPlainText()
        # Обновляем заголовок списка
        self.page_list.item(idx).setText(f"Стр.{idx + 1}  [{page.file_name}.htm]")
        if not silent:
            pass  # можно показать статус

    # ── Button handlers ───────────────────────────────
    def _add_button(self):
        if self._current_page_idx < 0:
            return
        dlg = ButtonDialog(self)
        if dlg.exec() == QDialog.Accepted:
            btn = dlg.get_button()
            self.model.pages[self._current_page_idx].buttons.append(btn)
            self._refresh_btn_table(self.model.pages[self._current_page_idx].buttons)

    def _edit_button(self):
        idx = self._current_page_idx
        row = self.btn_table.currentRow()
        if idx < 0 or row < 0:
            return
        btn = self.model.pages[idx].buttons[row]
        dlg = ButtonDialog(self, btn)
        if dlg.exec() == QDialog.Accepted:
            self.model.pages[idx].buttons[row] = dlg.get_button()
            self._refresh_btn_table(self.model.pages[idx].buttons)

    def _remove_button(self):
        idx = self._current_page_idx
        row = self.btn_table.currentRow()
        if idx < 0 or row < 0:
            return
        self.model.pages[idx].buttons.pop(row)
        self._refresh_btn_table(self.model.pages[idx].buttons)

    def _refresh_btn_table(self, buttons: list):
        action_labels = {
            "accept":    "Принять квест",
            "goto":      "Перейти",
            "custom":    "Кастомный",
            "next_cond": "Следующий cond",
            "close":     "Закрыть",
        }
        self.btn_table.setRowCount(0)
        for btn in buttons:
            row = self.btn_table.rowCount()
            self.btn_table.insertRow(row)
            self.btn_table.setItem(row, 0, QTableWidgetItem(btn.text))
            self.btn_table.setItem(row, 1, QTableWidgetItem(
                action_labels.get(btn.action_type, btn.action_type)
            ))
            self.btn_table.setItem(row, 2, QTableWidgetItem(btn.action_value))

    # ── Sync model ────────────────────────────────────
    def load_from_model(self):
        self._current_page_idx = -1
        self._refresh_page_list()
        self._clear_editor()
        if self.model.pages:
            self.page_list.setCurrentRow(0)
            self._set_editor_enabled(True)
        else:
            self._set_editor_enabled(False)

    def save_to_model(self):
        self._save_current_page(silent=True)


