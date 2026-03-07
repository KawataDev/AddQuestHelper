from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QSpinBox, QPushButton, QListWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QCheckBox, QLineEdit, QScrollArea,
    QFrame
)
from PySide6.QtCore import Qt
from core.quest_model import QuestModel, DropTask, BringTask, OwnItemTask


class TabTasks(QWidget):
    """Вкладка: Типы заданий квеста."""

    def __init__(self, model: QuestModel):
        super().__init__()
        self.model = model
        self._build_ui()
        self.load_from_model()

    def _build_ui(self):
        # Скролл для всей вкладки
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        root = QVBoxLayout(container)
        root.setSpacing(16)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("🎯  Задания квеста")
        title.setObjectName("label_title")
        root.addWidget(title)

        hint = QLabel(
            "<span style='color:#6c7086;font-size:11px;'>"
            "Выбери один или несколько типов заданий. Все активные задания будут включены в Java-код.<br>"
            "Убийство по счётчику настраивается во вкладке <b>🧑 НПЦ</b>."
            "</span>"
        )
        hint.setTextFormat(Qt.RichText)
        hint.setWordWrap(True)
        root.addWidget(hint)

        # ── 1. Выбить предмет с моба ──────────────────
        root.addWidget(self._build_drop_group())

        # ── 2. Принести предмет (доставка) ────────────
        root.addWidget(self._build_bring_group())

        # ── 3. Принести свой предмет ──────────────────
        root.addWidget(self._build_own_item_group())

        root.addStretch()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ── Группа: Выбить предмет с моба ────────────────
    def _build_drop_group(self) -> QGroupBox:
        grp = QGroupBox("📦  Выбить предмет с моба (drop-based)")
        grp.setToolTip(
            "Игрок убивает мобов и собирает выпавшие предметы.\n"
            "Пример: убей 20 Гремлинов, каждый с 50% шансом дропает 'Зуб Гремлина', собери 10 штук."
        )
        v = QVBoxLayout(grp)

        # Таблица заданий
        self.drop_table = QTableWidget(0, 5)
        self.drop_table.setHorizontalHeaderLabels(
            ["ID мобов", "ID предмета", "Шанс %", "Нужно шт", "По 1 шт"]
        )
        self.drop_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.drop_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.drop_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.drop_table.setFixedHeight(120)
        v.addWidget(self.drop_table)

        # Форма добавления
        form = QHBoxLayout()
        self.drop_mob_ids = QLineEdit()
        self.drop_mob_ids.setPlaceholderText("ID мобов через запятую: 18342, 18343")
        self.drop_mob_ids.setToolTip("NPC ID мобов через запятую. Дроп будет с каждого из них.")

        self.drop_item_id = QSpinBox()
        self.drop_item_id.setRange(1, 999999)
        self.drop_item_id.setPrefix("Item: ")
        self.drop_item_id.setFixedWidth(130)

        self.drop_chance = QSpinBox()
        self.drop_chance.setRange(1, 100)
        self.drop_chance.setValue(100)
        self.drop_chance.setSuffix(" %")
        self.drop_chance.setFixedWidth(80)

        self.drop_count = QSpinBox()
        self.drop_count.setRange(1, 9999)
        self.drop_count.setValue(1)
        self.drop_count.setPrefix("x")
        self.drop_count.setFixedWidth(80)

        btn_add = QPushButton("➕ Добавить")
        btn_add.clicked.connect(self._add_drop_task)
        btn_rem = QPushButton("🗑")
        btn_rem.setObjectName("btn_danger")
        btn_rem.setFixedWidth(36)
        btn_rem.clicked.connect(lambda: self._remove_row(self.drop_table))

        form.addWidget(self.drop_mob_ids)
        form.addWidget(self.drop_item_id)
        form.addWidget(self.drop_chance)
        form.addWidget(self.drop_count)
        form.addWidget(btn_add)
        form.addWidget(btn_rem)
        v.addLayout(form)

        self.chk_drop_auto = QCheckBox("Авто-завершение при достижении нужного количества")
        self.chk_drop_auto.setChecked(True)
        self.chk_drop_auto.setToolTip(
            "Если включено — награды выдаются и квест завершается автоматически.\n"
            "Если выключено — нужно поговорить с НПЦ для сдачи."
        )
        v.addWidget(self.chk_drop_auto)

        return grp

    # ── Группа: Принести предмет (доставка) ──────────
    def _build_bring_group(self) -> QGroupBox:
        grp = QGroupBox("📬  Принести предмет (доставка НПЦ → НПЦ)")
        grp.setToolTip(
            "НПЦ выдаёт игроку предмет при взятии квеста.\n"
            "Игрок должен доставить его другому НПЦ.\n"
            "Пример: взять Письмо → доставить Мастеру кузни."
        )
        v = QVBoxLayout(grp)

        self.bring_table = QTableWidget(0, 2)
        self.bring_table.setHorizontalHeaderLabels(["ID предмета (выдаётся при принятии)", "Кол-во"])
        self.bring_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.bring_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.bring_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.bring_table.setFixedHeight(100)
        v.addWidget(self.bring_table)

        form = QHBoxLayout()
        self.bring_item_id = QSpinBox()
        self.bring_item_id.setRange(1, 999999)
        self.bring_item_id.setPrefix("ID: ")
        self.bring_item_id.setFixedWidth(140)

        self.bring_count = QSpinBox()
        self.bring_count.setRange(1, 9999)
        self.bring_count.setValue(1)
        self.bring_count.setPrefix("x")
        self.bring_count.setFixedWidth(80)

        btn_add = QPushButton("➕ Добавить")
        btn_add.clicked.connect(self._add_bring_task)
        btn_rem = QPushButton("🗑")
        btn_rem.setObjectName("btn_danger")
        btn_rem.setFixedWidth(36)
        btn_rem.clicked.connect(lambda: self._remove_row(self.bring_table))

        form.addWidget(QLabel("Item ID:"))
        form.addWidget(self.bring_item_id)
        form.addWidget(QLabel("Кол-во:"))
        form.addWidget(self.bring_count)
        form.addWidget(btn_add)
        form.addWidget(btn_rem)
        form.addStretch()
        v.addLayout(form)

        hint = QLabel(
            "<span style='color:#6c7086;font-size:11px;'>"
            "💡 Предмет выдаётся при нажатии «Принять квест» и забирается при сдаче.<br>"
            "Промежуточный НПЦ для сдачи настрой во вкладке <b>🧑 НПЦ → Промежуточные НПЦ</b>."
            "</span>"
        )
        hint.setTextFormat(Qt.RichText)
        v.addWidget(hint)

        return grp

    # ── Группа: Принести свой предмет ────────────────
    def _build_own_item_group(self) -> QGroupBox:
        grp = QGroupBox("🎒  Принести свой предмет (у игрока уже есть)")
        grp.setToolTip(
            "Игрок должен сам найти и принести предмет НПЦ.\n"
            "Предмет НЕ выдаётся квестом — он должен быть у игрока.\n"
            "Пример: принеси 10 Волчьих Шкур."
        )
        v = QVBoxLayout(grp)

        self.own_table = QTableWidget(0, 3)
        self.own_table.setHorizontalHeaderLabels(["ID предмета", "Нужно шт", "Забрать у игрока"])
        self.own_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.own_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.own_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.own_table.setFixedHeight(100)
        v.addWidget(self.own_table)

        form = QHBoxLayout()
        self.own_item_id = QSpinBox()
        self.own_item_id.setRange(1, 999999)
        self.own_item_id.setPrefix("ID: ")
        self.own_item_id.setFixedWidth(140)

        self.own_count = QSpinBox()
        self.own_count.setRange(1, 9999)
        self.own_count.setValue(1)
        self.own_count.setPrefix("x")
        self.own_count.setFixedWidth(80)

        self.own_take = QCheckBox("Забрать")
        self.own_take.setChecked(True)
        self.own_take.setToolTip("Забрать предметы у игрока при сдаче квеста")

        btn_add = QPushButton("➕ Добавить")
        btn_add.clicked.connect(self._add_own_task)
        btn_rem = QPushButton("🗑")
        btn_rem.setObjectName("btn_danger")
        btn_rem.setFixedWidth(36)
        btn_rem.clicked.connect(lambda: self._remove_row(self.own_table))

        form.addWidget(QLabel("Item ID:"))
        form.addWidget(self.own_item_id)
        form.addWidget(QLabel("Нужно:"))
        form.addWidget(self.own_count)
        form.addWidget(self.own_take)
        form.addWidget(btn_add)
        form.addWidget(btn_rem)
        form.addStretch()
        v.addLayout(form)

        hint = QLabel(
            "<span style='color:#6c7086;font-size:11px;'>"
            "💡 В диалоге последней страницы добавь кнопку «Сдать задание».<br>"
            "Квест завершится когда у игрока будет нужное количество предмета."
            "</span>"
        )
        hint.setTextFormat(Qt.RichText)
        v.addWidget(hint)

        return grp

    # ── Handlers ──────────────────────────────────────
    def _add_drop_task(self):
        mobs_raw = self.drop_mob_ids.text().strip()
        if not mobs_raw:
            return
        row = self.drop_table.rowCount()
        self.drop_table.insertRow(row)
        self.drop_table.setItem(row, 0, QTableWidgetItem(mobs_raw))
        self.drop_table.setItem(row, 1, QTableWidgetItem(str(self.drop_item_id.value())))
        self.drop_table.setItem(row, 2, QTableWidgetItem(f"{self.drop_chance.value()}%"))
        self.drop_table.setItem(row, 3, QTableWidgetItem(str(self.drop_count.value())))
        item_one = QTableWidgetItem("✅")
        item_one.setTextAlignment(Qt.AlignCenter)
        self.drop_table.setItem(row, 4, item_one)

    def _add_bring_task(self):
        row = self.bring_table.rowCount()
        self.bring_table.insertRow(row)
        self.bring_table.setItem(row, 0, QTableWidgetItem(str(self.bring_item_id.value())))
        self.bring_table.setItem(row, 1, QTableWidgetItem(str(self.bring_count.value())))

    def _add_own_task(self):
        row = self.own_table.rowCount()
        self.own_table.insertRow(row)
        self.own_table.setItem(row, 0, QTableWidgetItem(str(self.own_item_id.value())))
        self.own_table.setItem(row, 1, QTableWidgetItem(str(self.own_count.value())))
        take = QTableWidgetItem("✅" if self.own_take.isChecked() else "❌")
        take.setTextAlignment(Qt.AlignCenter)
        take.setData(Qt.UserRole, self.own_take.isChecked())
        self.own_table.setItem(row, 2, take)

    def _remove_row(self, table: QTableWidget):
        row = table.currentRow()
        if row >= 0:
            table.removeRow(row)

    # ── Sync model ────────────────────────────────────
    def load_from_model(self):
        # Drop tasks
        self.drop_table.setRowCount(0)
        for dt in self.model.drop_tasks:
            row = self.drop_table.rowCount()
            self.drop_table.insertRow(row)
            self.drop_table.setItem(row, 0, QTableWidgetItem(", ".join(str(m) for m in dt.mob_ids)))
            self.drop_table.setItem(row, 1, QTableWidgetItem(str(dt.item_id)))
            self.drop_table.setItem(row, 2, QTableWidgetItem(f"{dt.drop_chance}%"))
            self.drop_table.setItem(row, 3, QTableWidgetItem(str(dt.required_count)))
            item_one = QTableWidgetItem("✅" if dt.always_one else "❌")
            item_one.setTextAlignment(Qt.AlignCenter)
            self.drop_table.setItem(row, 4, item_one)
        self.chk_drop_auto.setChecked(self.model.auto_complete_on_kill)

        # Bring tasks
        self.bring_table.setRowCount(0)
        for bt in self.model.bring_tasks:
            row = self.bring_table.rowCount()
            self.bring_table.insertRow(row)
            self.bring_table.setItem(row, 0, QTableWidgetItem(str(bt.item_id)))
            self.bring_table.setItem(row, 1, QTableWidgetItem(str(bt.give_count)))

        # Own item tasks
        self.own_table.setRowCount(0)
        for ot in self.model.own_item_tasks:
            row = self.own_table.rowCount()
            self.own_table.insertRow(row)
            self.own_table.setItem(row, 0, QTableWidgetItem(str(ot.item_id)))
            self.own_table.setItem(row, 1, QTableWidgetItem(str(ot.required_count)))
            take = QTableWidgetItem("✅" if ot.take_from_player else "❌")
            take.setTextAlignment(Qt.AlignCenter)
            take.setData(Qt.UserRole, ot.take_from_player)
            self.own_table.setItem(row, 2, take)

    def save_to_model(self):
        # Drop tasks
        self.model.drop_tasks = []
        self.model.auto_complete_on_kill = self.chk_drop_auto.isChecked()
        for row in range(self.drop_table.rowCount()):
            try:
                raw_mobs = self.drop_table.item(row, 0).text()
                mob_ids = [int(x.strip()) for x in raw_mobs.split(",") if x.strip()]
                item_id = int(self.drop_table.item(row, 1).text())
                chance = int(self.drop_table.item(row, 2).text().replace("%", ""))
                count = int(self.drop_table.item(row, 3).text())
                self.model.drop_tasks.append(
                    DropTask(mob_ids=mob_ids, item_id=item_id,
                             drop_chance=chance, required_count=count, always_one=True)
                )
            except (ValueError, AttributeError):
                pass

        # Bring tasks
        self.model.bring_tasks = []
        for row in range(self.bring_table.rowCount()):
            try:
                iid = int(self.bring_table.item(row, 0).text())
                cnt = int(self.bring_table.item(row, 1).text())
                self.model.bring_tasks.append(BringTask(item_id=iid, give_count=cnt))
            except (ValueError, AttributeError):
                pass

        # Own item tasks
        self.model.own_item_tasks = []
        for row in range(self.own_table.rowCount()):
            try:
                iid = int(self.own_table.item(row, 0).text())
                cnt = int(self.own_table.item(row, 1).text())
                take = bool(self.own_table.item(row, 2).data(Qt.UserRole))
                self.model.own_item_tasks.append(
                    OwnItemTask(item_id=iid, required_count=cnt, take_from_player=take)
                )
            except (ValueError, AttributeError):
                pass


