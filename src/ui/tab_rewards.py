from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QCheckBox, QLineEdit
)
from PySide6.QtCore import Qt
from core.quest_model import QuestModel, RewardItem


class TabRewards(QWidget):
    """Вкладка: Настройка наград."""

    def __init__(self, model: QuestModel):
        super().__init__()
        self.model = model
        self._build_ui()
        self.load_from_model()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("🏆  Награды за выполнение квеста")
        title.setObjectName("label_title")
        root.addWidget(title)

        # ── XP / SP / Adena ────────────────────────────
        grp_base = QGroupBox("Базовые награды")
        form = QVBoxLayout(grp_base)

        def _make_row(label: str, tooltip: str):
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setFixedWidth(80)
            edit = QLineEdit()
            edit.setPlaceholderText("0")
            edit.setToolTip(tooltip)
            row.addWidget(lbl)
            row.addWidget(edit)
            form.addLayout(row)
            return edit

        self.edit_xp = _make_row("XP:", "Количество опыта (учитывает рейт сервера)")
        self.edit_sp = _make_row("SP:", "Количество очков умений (skill points)")

        adena_row = QHBoxLayout()
        lbl_a = QLabel("Adena:")
        lbl_a.setFixedWidth(80)
        self.edit_adena = QLineEdit()
        self.edit_adena.setPlaceholderText("0")
        self.edit_adena.setToolTip("Количество аден")
        self.chk_adena_rate = QCheckBox("Учитывать рейт")
        self.chk_adena_rate.setChecked(True)
        self.chk_adena_rate.setToolTip(
            "Если включено — кол-во аден умножается на рейт сервера (RateQuestsReward)"
        )
        adena_row.addWidget(lbl_a)
        adena_row.addWidget(self.edit_adena)
        adena_row.addWidget(self.chk_adena_rate)
        form.addLayout(adena_row)

        root.addWidget(grp_base)

        # ── Предметы ───────────────────────────────────
        grp_items = QGroupBox("Предметы")
        vi = QVBoxLayout(grp_items)

        self.item_table = QTableWidget(0, 3)
        self.item_table.setHorizontalHeaderLabels(["ID предмета", "Количество", "Учёт рейта"])
        self.item_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.item_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.item_table.setEditTriggers(QAbstractItemView.DoubleClicked)
        self.item_table.setAlternatingRowColors(True)
        self.item_table.setToolTip(
            "ID предмета — из базы данных сервера\n"
            "Количество — сколько выдать\n"
            "Учёт рейта — умножать ли на рейт квестов"
        )
        vi.addWidget(self.item_table)

        add_row = QHBoxLayout()
        self.spin_item_id = QSpinBox()
        self.spin_item_id.setRange(1, 999999)
        self.spin_item_id.setPrefix("ID: ")
        self.spin_item_id.setFixedWidth(140)

        self.spin_item_count = QSpinBox()
        self.spin_item_count.setRange(1, 999999999)
        self.spin_item_count.setPrefix("x")
        self.spin_item_count.setFixedWidth(120)

        self.chk_item_rate = QCheckBox("Рейт")
        self.chk_item_rate.setToolTip("Учитывать рейт квестов при выдаче")

        btn_add_item = QPushButton("➕ Добавить")
        btn_add_item.clicked.connect(self._add_item)

        btn_rem_item = QPushButton("🗑 Удалить")
        btn_rem_item.setObjectName("btn_danger")
        btn_rem_item.clicked.connect(self._remove_item)

        add_row.addWidget(self.spin_item_id)
        add_row.addWidget(self.spin_item_count)
        add_row.addWidget(self.chk_item_rate)
        add_row.addWidget(btn_add_item)
        add_row.addWidget(btn_rem_item)
        add_row.addStretch()
        vi.addLayout(add_row)

        root.addWidget(grp_items)

        # ── Подсказка ──────────────────────────────────
        hint = QLabel(
            "<span style='color:#6c7086;font-size:11px;'>"
            "💡 <b>Adena ID = 57</b>. Предметы выдаются методом <code>st.giveItems()</code>.<br>"
            "Рейт квестов настраивается в конфиге сервера (RateQuestsReward)."
            "</span>"
        )
        hint.setTextFormat(Qt.RichText)
        root.addWidget(hint)

        root.addStretch()

    # ── Handlers ──────────────────────────────────────
    def _add_item(self):
        item_id = self.spin_item_id.value()
        count = self.spin_item_count.value()
        is_rated = self.chk_item_rate.isChecked()
        row = self.item_table.rowCount()
        self.item_table.insertRow(row)
        self.item_table.setItem(row, 0, QTableWidgetItem(str(item_id)))
        self.item_table.setItem(row, 1, QTableWidgetItem(str(count)))
        chk_item = QTableWidgetItem("✅" if is_rated else "❌")
        chk_item.setTextAlignment(Qt.AlignCenter)
        chk_item.setData(Qt.UserRole, is_rated)
        self.item_table.setItem(row, 2, chk_item)

    def _remove_item(self):
        row = self.item_table.currentRow()
        if row >= 0:
            self.item_table.removeRow(row)

    # ── Sync model ────────────────────────────────────
    def load_from_model(self):
        self.edit_xp.setText(str(self.model.reward_xp) if self.model.reward_xp else "")
        self.edit_sp.setText(str(self.model.reward_sp) if self.model.reward_sp else "")
        self.edit_adena.setText(str(self.model.reward_adena) if self.model.reward_adena else "")
        self.chk_adena_rate.setChecked(self.model.reward_adena_rated)

        self.item_table.setRowCount(0)
        for item in self.model.reward_items:
            row = self.item_table.rowCount()
            self.item_table.insertRow(row)
            self.item_table.setItem(row, 0, QTableWidgetItem(str(item.item_id)))
            self.item_table.setItem(row, 1, QTableWidgetItem(str(item.count)))
            chk_item = QTableWidgetItem("✅" if item.is_rated else "❌")
            chk_item.setTextAlignment(Qt.AlignCenter)
            chk_item.setData(Qt.UserRole, item.is_rated)
            self.item_table.setItem(row, 2, chk_item)

    def save_to_model(self):
        def _int(val: str) -> int:
            try:
                return int(val.replace(" ", "").replace(",", ""))
            except ValueError:
                return 0

        self.model.reward_xp = _int(self.edit_xp.text())
        self.model.reward_sp = _int(self.edit_sp.text())
        self.model.reward_adena = _int(self.edit_adena.text())
        self.model.reward_adena_rated = self.chk_adena_rate.isChecked()

        self.model.reward_items = []
        for row in range(self.item_table.rowCount()):
            try:
                iid = int(self.item_table.item(row, 0).text())
                cnt = int(self.item_table.item(row, 1).text())
                rated = bool(self.item_table.item(row, 2).data(Qt.UserRole))
                self.model.reward_items.append(RewardItem(item_id=iid, count=cnt, is_rated=rated))
            except (ValueError, AttributeError):
                pass


