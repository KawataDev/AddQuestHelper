from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QListWidget, QListWidgetItem,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt
from core.quest_model import QuestModel, KillTarget


class TabNpcs(QWidget):
    """Вкладка: Настройка НПЦ и мобов."""

    def __init__(self, model: QuestModel):
        super().__init__()
        self.model = model
        self._build_ui()
        self.load_from_model()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("🧑  НПЦ и цели убийства")
        title.setObjectName("label_title")
        root.addWidget(title)

        # ── Стартовые НПЦ ─────────────────────────────
        root.addWidget(self._make_npc_list_group(
            "Стартовые НПЦ (дают квест)",
            "start",
            "ID НПЦ, который будет давать квест игроку.\n"
            "Можно добавить несколько — квест будет доступен у всех."
        ))

        # ── Дополнительные Talk-НПЦ ───────────────────
        root.addWidget(self._make_npc_list_group(
            "Промежуточные НПЦ (Talk-only)",
            "talk",
            "НПЦ, с которыми можно говорить в ходе квеста,\n"
            "но они не выдают его. Например, промежуточный этап."
        ))

        # ── Мобы для убийства ─────────────────────────
        grp_kill = QGroupBox("Мобы для убийства")
        grp_kill.setToolTip("Добавьте мобов, которых нужно убить для прогресса квеста.")
        vk = QVBoxLayout(grp_kill)

        self.kill_table = QTableWidget(0, 3)
        self.kill_table.setHorizontalHeaderLabels(["ID моба", "Переменная", "Кол-во"])
        self.kill_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.kill_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.kill_table.setEditTriggers(QAbstractItemView.DoubleClicked)
        self.kill_table.setAlternatingRowColors(True)
        self.kill_table.setToolTip(
            "ID моба — NPC ID монстра\n"
            "Переменная — имя переменной счётчика (kills, mob1, mob2...)\n"
            "Кол-во — сколько нужно убить"
        )
        vk.addWidget(self.kill_table)

        kill_btns = QHBoxLayout()
        self.spin_kill_id = QSpinBox()
        self.spin_kill_id.setRange(1, 999999)
        self.spin_kill_id.setPrefix("ID: ")
        self.spin_kill_id.setFixedWidth(130)

        self.spin_kill_count = QSpinBox()
        self.spin_kill_count.setRange(1, 9999)
        self.spin_kill_count.setPrefix("Кол: ")
        self.spin_kill_count.setFixedWidth(110)

        btn_add_kill = QPushButton("➕ Добавить")
        btn_add_kill.clicked.connect(self._add_kill)
        btn_rem_kill = QPushButton("🗑 Удалить")
        btn_rem_kill.setObjectName("btn_danger")
        btn_rem_kill.clicked.connect(self._remove_kill)

        kill_btns.addWidget(QLabel("ID:"))
        kill_btns.addWidget(self.spin_kill_id)
        kill_btns.addWidget(QLabel("Кол-во:"))
        kill_btns.addWidget(self.spin_kill_count)
        kill_btns.addWidget(btn_add_kill)
        kill_btns.addWidget(btn_rem_kill)
        kill_btns.addStretch()
        vk.addLayout(kill_btns)

        root.addWidget(grp_kill)

    def _make_npc_list_group(self, title: str, mode: str, tooltip: str) -> QGroupBox:
        grp = QGroupBox(title)
        grp.setToolTip(tooltip)
        v = QVBoxLayout(grp)

        lst = QListWidget()
        lst.setFixedHeight(110)
        v.addWidget(lst)

        btns = QHBoxLayout()
        spin = QSpinBox()
        spin.setRange(1, 999999)
        spin.setPrefix("ID: ")
        spin.setFixedWidth(140)

        btn_add = QPushButton("➕ Добавить")
        btn_rem = QPushButton("🗑 Удалить")
        btn_rem.setObjectName("btn_danger")

        if mode == "start":
            self.lst_start = lst
            btn_add.clicked.connect(lambda: self._add_npc(self.lst_start, spin))
            btn_rem.clicked.connect(lambda: self._rem_npc(self.lst_start))
        else:
            self.lst_talk = lst
            btn_add.clicked.connect(lambda: self._add_npc(self.lst_talk, spin))
            btn_rem.clicked.connect(lambda: self._rem_npc(self.lst_talk))

        btns.addWidget(spin)
        btns.addWidget(btn_add)
        btns.addWidget(btn_rem)
        btns.addStretch()
        v.addLayout(btns)
        return grp

    # ── Handlers ──────────────────────────────────────
    def _add_npc(self, lst: QListWidget, spin: QSpinBox):
        npc_id = spin.value()
        for i in range(lst.count()):
            if lst.item(i).text() == str(npc_id):
                return  # уже есть
        lst.addItem(str(npc_id))

    def _rem_npc(self, lst: QListWidget):
        row = lst.currentRow()
        if row >= 0:
            lst.takeItem(row)

    def _add_kill(self):
        npc_id = self.spin_kill_id.value()
        count = self.spin_kill_count.value()
        row = self.kill_table.rowCount()
        self.kill_table.insertRow(row)
        var_name = f"kills_{npc_id}" if row > 0 else "kills"
        self.kill_table.setItem(row, 0, QTableWidgetItem(str(npc_id)))
        self.kill_table.setItem(row, 1, QTableWidgetItem(var_name))
        self.kill_table.setItem(row, 2, QTableWidgetItem(str(count)))

    def _remove_kill(self):
        row = self.kill_table.currentRow()
        if row >= 0:
            self.kill_table.removeRow(row)

    # ── Sync model ────────────────────────────────────
    def load_from_model(self):
        self.lst_start.clear()
        for nid in self.model.start_npc_ids:
            self.lst_start.addItem(str(nid))

        self.lst_talk.clear()
        for nid in self.model.talk_npc_ids:
            self.lst_talk.addItem(str(nid))

        self.kill_table.setRowCount(0)
        for kt in self.model.kill_targets:
            row = self.kill_table.rowCount()
            self.kill_table.insertRow(row)
            self.kill_table.setItem(row, 0, QTableWidgetItem(str(kt.npc_id)))
            self.kill_table.setItem(row, 1, QTableWidgetItem(kt.var_name))
            self.kill_table.setItem(row, 2, QTableWidgetItem(str(kt.count)))

    def save_to_model(self):
        self.model.start_npc_ids = [
            int(self.lst_start.item(i).text())
            for i in range(self.lst_start.count())
        ]
        self.model.talk_npc_ids = [
            int(self.lst_talk.item(i).text())
            for i in range(self.lst_talk.count())
        ]
        self.model.kill_targets = []
        for row in range(self.kill_table.rowCount()):
            try:
                nid = int(self.kill_table.item(row, 0).text())
                var = self.kill_table.item(row, 1).text().strip() or "kills"
                cnt = int(self.kill_table.item(row, 2).text())
                self.model.kill_targets.append(KillTarget(npc_id=nid, var_name=var, count=cnt))
            except (ValueError, AttributeError):
                pass


