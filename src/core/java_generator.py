from core.quest_model import QuestModel, DropTask, BringTask, OwnItemTask


def generate_java(model: QuestModel) -> str:
    ln = []
    cn = model.get_class_name()

    has_kill_count = bool(model.kill_targets)
    has_drop      = bool(model.drop_tasks)
    has_bring     = bool(model.bring_tasks)
    has_own_item  = bool(model.own_item_tasks)
    has_kill      = has_kill_count or has_drop
    needs_rnd     = has_drop
    has_items     = bool(model.quest_item_ids)

    # ── Package & Imports ─────────────────────────────
    ln.append("package quests;")
    ln.append("")
    if needs_rnd:
        ln.append("import l2s.commons.util.Rnd;")
    ln.append("import l2s.gameserver.model.instances.NpcInstance;")
    ln.append("import l2s.gameserver.model.quest.QuestState;")
    ln.append("")

    # ── Class ─────────────────────────────────────────
    ln.append(f"public class {cn} extends QuestScript")
    ln.append("{")

    # ── Constants ─────────────────────────────────────
    if model.start_npc_ids:
        ids = ", ".join(str(i) for i in model.start_npc_ids)
        ln.append(f"\tprivate static final int[] START_NPCS = {{ {ids} }};")
    if model.talk_npc_ids:
        ids = ", ".join(str(i) for i in model.talk_npc_ids)
        ln.append(f"\tprivate static final int[] TALK_NPCS  = {{ {ids} }};")

    for kt in model.kill_targets:
        ln.append(f"\tprivate static final int MOB_{kt.npc_id}  = {kt.npc_id};")

    for dt in model.drop_tasks:
        for mid in dt.mob_ids:
            ln.append(f"\tprivate static final int MOB_{mid}   = {mid};")
        ln.append(f"\tprivate static final int ITEM_{dt.item_id} = {dt.item_id};  // дроп предмет")

    for bt in model.bring_tasks:
        ln.append(f"\tprivate static final int ITEM_{bt.item_id} = {bt.item_id};  // предмет доставки")

    for ot in model.own_item_tasks:
        ln.append(f"\tprivate static final int ITEM_{ot.item_id} = {ot.item_id};  // требуемый предмет")

    if has_items:
        for iid in model.quest_item_ids:
            ln.append(f"\tprivate static final int QUEST_ITEM_{iid} = {iid};")

    ln.append("")

    # ── Constructor ───────────────────────────────────
    ln.append(f"\tpublic {cn}()")
    ln.append("\t{")
    ln.append(f"\t\tsuper({model.party_type}, {model.repeat_type});")
    ln.append("")

    if model.start_npc_ids:
        ln.append("\t\taddStartNpc(START_NPCS);")
        ln.append("\t\taddTalkId(START_NPCS);")
    if model.talk_npc_ids:
        ln.append("\t\taddTalkId(TALK_NPCS);")

    # Kill by count
    for kt in model.kill_targets:
        ln.append(f"\t\taddKillNpcWithLog(1, \"{kt.var_name}\", {kt.count}, MOB_{kt.npc_id});")

    # Drop tasks — addKillId
    for dt in model.drop_tasks:
        mobs = ", ".join(f"MOB_{m}" for m in dt.mob_ids)
        ln.append(f"\t\taddKillId({mobs});")
        ln.append(f"\t\taddQuestItem(ITEM_{dt.item_id});")

    # Bring tasks — addQuestItem
    for bt in model.bring_tasks:
        ln.append(f"\t\taddQuestItem(ITEM_{bt.item_id});")

    if has_items:
        items_str = ", ".join(f"QUEST_ITEM_{i}" for i in model.quest_item_ids)
        ln.append(f"\t\taddQuestItem({items_str});")

    ln.append("\t}")
    ln.append("")

    # ── onEvent ───────────────────────────────────────
    ln.append("\t@Override")
    ln.append("\tpublic String onEvent(String event, QuestState st, NpcInstance npc)")
    ln.append("\t{")

    events = _collect_events(model)
    if events:
        first = True
        for ev_name, code_lines in events.items():
            kw = "if" if first else "else if"
            ln.append(f"\t\t{kw}(event.equalsIgnoreCase(\"{ev_name}\"))")
            ln.append("\t\t{")
            for cl in code_lines:
                ln.append(f"\t\t\t{cl}")
            ln.append("\t\t}")
            first = False
    else:
        ln.append("\t\t// Нет кастомных событий")

    ln.append("\t\treturn event;")
    ln.append("\t}")
    ln.append("")

    # ── onTalk ────────────────────────────────────────
    ln.append("\t@Override")
    ln.append("\tpublic String onTalk(NpcInstance npc, QuestState st)")
    ln.append("\t{")
    ln.append("\t\tint cond = st.getCond();")
    ln.append("")

    if model.min_level > 1:
        ln.append(f"\t\tif(cond == 0 && st.getPlayer().getLevel() < {model.min_level})")
        ln.append(f"\t\t\treturn \"npc_level_too_low.htm\";")
        ln.append("")

    # Page dialogs
    for i, page in enumerate(model.pages):
        fname = _htm(page.file_name or model.get_default_page_name(i))
        ln.append(f"\t\tif(cond == {i})")
        ln.append(f"\t\t\treturn \"{fname}\";")
        ln.append("")

    # Own item task completion (bring player's own item)
    if has_own_item and not has_kill_count and not has_drop:
        cond_complete = len(model.pages)
        ln.append(f"\t\t// Принести свой предмет — проверка при cond == {cond_complete}")
        for ot in model.own_item_tasks:
            ln.append(f"\t\tif(cond == {cond_complete} && st.getQuestItemsCount(ITEM_{ot.item_id}) >= {ot.required_count})")
            ln.append("\t\t{")
            if ot.take_from_player:
                ln.append(f"\t\t\tst.takeItems(ITEM_{ot.item_id}, {ot.required_count});")
            _write_rewards(ln, model, "\t\t\t")
            ln.append("\t\t\tst.finishQuest();")
            ln.append("\t\t\treturn null;")
            ln.append("\t\t}")
            ln.append("")

    # Bring task delivery completion (after delivering to NPC)
    if has_bring and not has_kill_count:
        for bt in model.bring_tasks:
            ln.append(f"\t\t// Доставка предмета {bt.item_id} — сдача")
            ln.append(f"\t\tif(cond == 1 && st.getQuestItemsCount(ITEM_{bt.item_id}) >= 1)")
            ln.append("\t\t{")
            ln.append(f"\t\t\tst.takeItems(ITEM_{bt.item_id}, -1);")
            _write_rewards(ln, model, "\t\t\t")
            ln.append("\t\t\tst.finishQuest();")
            ln.append("\t\t\treturn null;")
            ln.append("\t\t}")
            ln.append("")

    # Drop task completion via talk (if not auto-complete)
    if has_drop and not model.auto_complete_on_kill:
        for dt in model.drop_tasks:
            ln.append(f"\t\t// Сдать собранные предметы ({dt.item_id})")
            ln.append(f"\t\tif(cond == 2 && st.getQuestItemsCount(ITEM_{dt.item_id}) >= {dt.required_count})")
            ln.append("\t\t{")
            ln.append(f"\t\t\tst.takeItems(ITEM_{dt.item_id}, {dt.required_count});")
            _write_rewards(ln, model, "\t\t\t")
            ln.append("\t\t\tst.finishQuest();")
            ln.append("\t\t\treturn null;")
            ln.append("\t\t}")
            ln.append("")

    ln.append("\t\treturn NO_QUEST_DIALOG;")
    ln.append("\t}")
    ln.append("")

    # ── onKill ────────────────────────────────────────
    if has_kill:
        ln.append("\t@Override")
        ln.append("\tpublic String onKill(NpcInstance npc, QuestState st)")
        ln.append("\t{")
        ln.append("\t\tif(st.getCond() != 1)")
        ln.append("\t\t\treturn null;")
        ln.append("")

        # Kill by count (updateKill)
        if has_kill_count:
            ln.append("\t\t// Счётчик убийств")
            ln.append("\t\tif(updateKill(npc, st))")
            ln.append("\t\t{")
            if model.auto_complete_on_kill:
                _write_rewards(ln, model, "\t\t\t")
                ln.append("\t\t\tst.finishQuest();")
            else:
                ln.append("\t\t\tst.setCond(2);  // переходим к следующему этапу")
            ln.append("\t\t}")
            ln.append("")

        # Drop tasks
        for dt in model.drop_tasks:
            mob_check = " || ".join(
                f"npc.getNpcId() == MOB_{m}" for m in dt.mob_ids
            )
            chance_str = "" if dt.drop_chance >= 100 else f" && Rnd.chance({dt.drop_chance})"
            ln.append(f"\t\t// Дроп предмета {dt.item_id} с мобов")
            ln.append(f"\t\tif(({mob_check})")
            ln.append(f"\t\t\t\t&& st.getQuestItemsCount(ITEM_{dt.item_id}) < {dt.required_count}{chance_str})")
            ln.append("\t\t{")
            if dt.always_one:
                ln.append(f"\t\t\tst.giveItems(ITEM_{dt.item_id}, 1, true, true);")
            if model.auto_complete_on_kill:
                ln.append(f"\t\t\tif(st.getQuestItemsCount(ITEM_{dt.item_id}) >= {dt.required_count})")
                ln.append("\t\t\t{")
                _write_rewards(ln, model, "\t\t\t\t")
                ln.append("\t\t\t\tst.finishQuest();")
                ln.append("\t\t\t}")
                ln.append("\t\t\telse")
                ln.append("\t\t\t\tst.playSound(SOUND_ITEMGET);")
            else:
                ln.append(f"\t\t\tif(st.getQuestItemsCount(ITEM_{dt.item_id}) >= {dt.required_count})")
                ln.append("\t\t\t\tst.setCond(2);")
                ln.append("\t\t\telse")
                ln.append("\t\t\t\tst.playSound(SOUND_ITEMGET);")
            ln.append("\t\t}")
            ln.append("")

        ln.append("\t\treturn null;")
        ln.append("\t}")
        ln.append("")

    ln.append("}")
    return "\n".join(ln)


# ── Helpers ──────────────────────────────────────────────

def _collect_events(model: QuestModel) -> dict:
    events = {}

    # Кнопки диалогов
    for btn in [b for p in model.pages for b in p.buttons]:
        if btn.action_type == "accept":
            ev = "quest_accept"
            if ev not in events:
                code = [
                    "st.setCond(1);",
                    "st.playSound(SOUND_ACCEPT);",
                ]
                # Если есть доставка — выдаём предмет при принятии
                for bt in model.bring_tasks:
                    code.append(f"st.giveItems(ITEM_{bt.item_id}, {bt.give_count}, false, false);")
                code.append("return null;")
                events[ev] = code

        elif btn.action_type == "goto":
            ev = f"goto_{btn.action_value.replace('.htm', '')}"
            if ev not in events:
                events[ev] = [f"return \"{_htm(btn.action_value)}\";"]

        elif btn.action_type == "custom":
            ev = btn.action_value.strip()
            if ev and ev not in events:
                events[ev] = ["// TODO: обработай это событие", "return null;"]

    return events


def _write_rewards(ln: list, model: QuestModel, indent: str):
    if model.reward_adena > 0:
        rated = "true, true" if model.reward_adena_rated else "false, false"
        ln.append(f"{indent}st.giveItems(ADENA_ID, {model.reward_adena}L, {rated});")
    for item in model.reward_items:
        rated = "true, true" if item.is_rated else "false, false"
        ln.append(f"{indent}st.giveItems({item.item_id}, {item.count}L, {rated});")
    if model.reward_xp > 0 or model.reward_sp > 0:
        ln.append(f"{indent}st.addExpAndSp({model.reward_xp}L, {model.reward_sp}L);")


def _htm(name: str) -> str:
    if not name:
        return name
    return name if name.endswith(".htm") else name + ".htm"
