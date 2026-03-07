from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QGroupBox, QLabel, QLineEdit, QSpinBox, QComboBox, QCheckBox
)
from PySide6.QtCore import Qt
from core.quest_model import QuestModel


class TabQuest(QWidget):
    """Вкладка: Основные настройки квеста."""

    def __init__(self, model: QuestModel):
        super().__init__()
        self.model = model
        self._build_ui()
        self.load_from_model()

    # ── UI ────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(20, 20, 20, 20)

        # ── Заголовок ──────────────────────────────────
        title = QLabel("⚙️  Настройки квеста")
        title.setObjectName("label_title")
        root.addWidget(title)

        # ── Группа: Идентификация ──────────────────────
        grp_id = QGroupBox("Идентификация")
        form_id = QFormLayout(grp_id)
        form_id.setSpacing(10)

        self.spin_id = QSpinBox()
        self.spin_id.setRange(1, 99999)
        self.spin_id.setValue(10600)
        self.spin_id.setToolTip("Уникальный числовой ID квеста (напр. 10600)")
        form_id.addRow("ID квеста:", self.spin_id)

        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("MyCustomQuest (без пробелов, латиница)")
        self.edit_name.setToolTip(
            "Название квеста — станет частью имени Java-класса: _10600_MyCustomQuest"
        )
        form_id.addRow("Название квеста:", self.edit_name)

        hint = QLabel("Имя класса: <b>_10600_MyCustomQuest</b>")
        hint.setObjectName("label_hint")
        self.edit_name.textChanged.connect(
            lambda t: hint.setText(f"Имя класса: <b>_{self.spin_id.value()}_{t}</b>")
        )
        self.spin_id.valueChanged.connect(
            lambda v: hint.setText(
                f"Имя класса: <b>_{v}_{self.edit_name.text()}</b>"
            )
        )
        form_id.addRow("", hint)
        root.addWidget(grp_id)

        # ── Группа: Тип квеста ─────────────────────────
        grp_type = QGroupBox("Тип квеста")
        form_type = QFormLayout(grp_type)
        form_type.setSpacing(10)

        self.combo_repeat = QComboBox()
        self.combo_repeat.addItems(["ONETIME", "REPEATABLE", "DAILY"])
        self.combo_repeat.setToolTip(
            "ONETIME — одноразовый\n"
            "REPEATABLE — повторяемый\n"
            "DAILY — ежедневный"
        )
        form_type.addRow("Повторение:", self.combo_repeat)

        self.combo_party = QComboBox()
        self.combo_party.addItems(["PARTY_NONE", "PARTY_ONE", "PARTY_ALL", "COMMAND_CHANNEL"])
        self.combo_party.setToolTip(
            "PARTY_NONE — только один игрок\n"
            "PARTY_ONE — один из пати\n"
            "PARTY_ALL — вся пати\n"
            "COMMAND_CHANNEL — командный канал"
        )
        form_type.addRow("Тип пати:", self.combo_party)

        self.spin_level = QSpinBox()
        self.spin_level.setRange(1, 85)
        self.spin_level.setValue(1)
        self.spin_level.setToolTip("Минимальный уровень игрока для взятия квеста")
        form_type.addRow("Мин. уровень:", self.spin_level)

        root.addWidget(grp_type)

        # ── Группа: Дополнительно ─────────────────────
        grp_extra = QGroupBox("Дополнительно")
        form_extra = QVBoxLayout(grp_extra)

        self.chk_auto = QCheckBox(
            "Авто-завершение при выполнении убийств (финал прямо в onKill)"
        )
        self.chk_auto.setChecked(True)
        self.chk_auto.setToolTip(
            "Если включено — награды выдаются и квест завершается\n"
            "автоматически как только достигнут счётчик убийств.\n"
            "Если выключено — нужно ещё раз поговорить с НПЦ."
        )
        form_extra.addWidget(self.chk_auto)
        root.addWidget(grp_extra)

        root.addStretch()

    # ── Sync model ────────────────────────────────────
    def load_from_model(self):
        self.spin_id.setValue(self.model.quest_id)
        self.edit_name.setText(self.model.quest_name)
        self.combo_repeat.setCurrentText(self.model.repeat_type)
        self.combo_party.setCurrentText(self.model.party_type)
        self.spin_level.setValue(self.model.min_level)
        self.chk_auto.setChecked(self.model.auto_complete_on_kill)

    def save_to_model(self):
        self.model.quest_id = self.spin_id.value()
        self.model.quest_name = self.edit_name.text().strip() or "MyCustomQuest"
        self.model.repeat_type = self.combo_repeat.currentText()
        self.model.party_type = self.combo_party.currentText()
        self.model.min_level = self.spin_level.value()
        self.model.auto_complete_on_kill = self.chk_auto.isChecked()


