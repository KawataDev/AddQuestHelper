from dataclasses import dataclass, field
from typing import List
import json


# ─────────────────────────────────────────────────────────
#  Базовые элементы
# ─────────────────────────────────────────────────────────

@dataclass
class KillTarget:
    """Убить N мобов (счётчик в UI квеста)."""
    npc_id: int = 0
    var_name: str = "kills"
    count: int = 1


@dataclass
class DropTask:
    """Выбить предмет с моба с шансом (собрать N штук)."""
    mob_ids: List[int] = field(default_factory=list)  # NPC ID мобов
    item_id: int = 0          # какой предмет дропается
    drop_chance: int = 100    # шанс дропа в %
    required_count: int = 1   # сколько нужно собрать
    always_one: bool = True   # дропает по 1 за раз


@dataclass
class BringTask:
    """Принести предмет, который НПЦ даёт в начале квеста (доставка)."""
    item_id: int = 0          # предмет, который выдаётся при принятии
    give_count: int = 1       # сколько выдать


@dataclass
class OwnItemTask:
    """Принести предмет, который уже есть у игрока (не квестовый)."""
    item_id: int = 0          # ID предмета
    required_count: int = 1   # сколько нужно принести
    take_from_player: bool = True  # забрать у игрока при сдаче


@dataclass
class Button:
    text: str = "Принять"
    # accept | goto | custom | next_cond | close
    action_type: str = "accept"
    action_value: str = ""


@dataclass
class DialogPage:
    file_name: str = ""
    content: str = ""
    buttons: List[Button] = field(default_factory=list)


@dataclass
class RewardItem:
    item_id: int = 57
    count: int = 1
    is_rated: bool = False


# ─────────────────────────────────────────────────────────
#  Главная модель
# ─────────────────────────────────────────────────────────

@dataclass
class QuestModel:
    # Основные параметры
    quest_id: int = 10600
    quest_name: str = "MyCustomQuest"
    repeat_type: str = "ONETIME"
    party_type: str = "PARTY_NONE"
    min_level: int = 1

    # НПЦ
    start_npc_ids: List[int] = field(default_factory=list)
    talk_npc_ids: List[int] = field(default_factory=list)

    # Задания — Убить (счётчик)
    kill_targets: List[KillTarget] = field(default_factory=list)
    auto_complete_on_kill: bool = True

    # Задания — Выбить предмет с моба
    drop_tasks: List[DropTask] = field(default_factory=list)

    # Задания — Принести (НПЦ даёт предмет → доставить)
    bring_tasks: List[BringTask] = field(default_factory=list)

    # Задания — Принести свой предмет
    own_item_tasks: List[OwnItemTask] = field(default_factory=list)

    # Квестовые предметы (убираются при отмене)
    quest_item_ids: List[int] = field(default_factory=list)

    # Диалоги
    pages: List[DialogPage] = field(default_factory=list)

    # Награды
    reward_xp: int = 0
    reward_sp: int = 0
    reward_adena: int = 0
    reward_adena_rated: bool = True
    reward_items: List[RewardItem] = field(default_factory=list)

    # ── Утилиты ──────────────────────────────────────
    def get_class_name(self) -> str:
        return f"_{self.quest_id}_{self.quest_name}"

    def get_default_page_name(self, index: int) -> str:
        return f"npc_q{self.quest_id}_{index + 1:02d}"

    def has_any_task(self) -> bool:
        return bool(
            self.kill_targets or self.drop_tasks or
            self.bring_tasks or self.own_item_tasks
        )

    # ── Сериализация ─────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "quest_id": self.quest_id,
            "quest_name": self.quest_name,
            "repeat_type": self.repeat_type,
            "party_type": self.party_type,
            "min_level": self.min_level,
            "start_npc_ids": self.start_npc_ids,
            "talk_npc_ids": self.talk_npc_ids,
            "kill_targets": [{"npc_id": k.npc_id, "var_name": k.var_name, "count": k.count}
                             for k in self.kill_targets],
            "auto_complete_on_kill": self.auto_complete_on_kill,
            "drop_tasks": [
                {"mob_ids": d.mob_ids, "item_id": d.item_id,
                 "drop_chance": d.drop_chance, "required_count": d.required_count,
                 "always_one": d.always_one}
                for d in self.drop_tasks
            ],
            "bring_tasks": [
                {"item_id": b.item_id, "give_count": b.give_count}
                for b in self.bring_tasks
            ],
            "own_item_tasks": [
                {"item_id": o.item_id, "required_count": o.required_count,
                 "take_from_player": o.take_from_player}
                for o in self.own_item_tasks
            ],
            "quest_item_ids": self.quest_item_ids,
            "pages": [
                {"file_name": p.file_name, "content": p.content,
                 "buttons": [{"text": b.text, "action_type": b.action_type,
                              "action_value": b.action_value} for b in p.buttons]}
                for p in self.pages
            ],
            "reward_xp": self.reward_xp,
            "reward_sp": self.reward_sp,
            "reward_adena": self.reward_adena,
            "reward_adena_rated": self.reward_adena_rated,
            "reward_items": [{"item_id": r.item_id, "count": r.count, "is_rated": r.is_rated}
                             for r in self.reward_items],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: dict) -> "QuestModel":
        m = cls()
        m.quest_id = data.get("quest_id", 10600)
        m.quest_name = data.get("quest_name", "MyCustomQuest")
        m.repeat_type = data.get("repeat_type", "ONETIME")
        m.party_type = data.get("party_type", "PARTY_NONE")
        m.min_level = data.get("min_level", 1)
        m.start_npc_ids = data.get("start_npc_ids", [])
        m.talk_npc_ids = data.get("talk_npc_ids", [])
        m.kill_targets = [KillTarget(**k) for k in data.get("kill_targets", [])]
        m.auto_complete_on_kill = data.get("auto_complete_on_kill", True)
        m.drop_tasks = [DropTask(**d) for d in data.get("drop_tasks", [])]
        m.bring_tasks = [BringTask(**b) for b in data.get("bring_tasks", [])]
        m.own_item_tasks = [OwnItemTask(**o) for o in data.get("own_item_tasks", [])]
        m.quest_item_ids = data.get("quest_item_ids", [])
        m.pages = []
        for p in data.get("pages", []):
            page = DialogPage(
                file_name=p.get("file_name", ""),
                content=p.get("content", ""),
                buttons=[Button(**b) for b in p.get("buttons", [])]
            )
            m.pages.append(page)
        m.reward_xp = data.get("reward_xp", 0)
        m.reward_sp = data.get("reward_sp", 0)
        m.reward_adena = data.get("reward_adena", 0)
        m.reward_adena_rated = data.get("reward_adena_rated", True)
        m.reward_items = [RewardItem(**r) for r in data.get("reward_items", [])]
        return m

    @classmethod
    def from_json(cls, s: str) -> "QuestModel":
        return cls.from_dict(json.loads(s))
