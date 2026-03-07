from core.quest_model import QuestModel, DialogPage, Button


def generate_html(page: DialogPage, model: QuestModel) -> str:
    """Генерирует HTML-файл диалога."""
    parts = ["<html><body>"]

    # Текст диалога
    if page.content.strip():
        text = page.content.strip().replace("\n", "<br>\n")
        parts.append(text)

    # Кнопки
    if page.buttons:
        parts.append("")
        for btn in page.buttons:
            action = _build_action(btn, model)
            if action:
                parts.append(f'<a action="{action}">{btn.text}</a>')
            else:
                parts.append(f'<!-- Кнопка "{btn.text}" — action не задан -->')

    parts.append("</body></html>")
    return "\n".join(parts)


def _build_action(btn: Button, model: QuestModel) -> str:
    qid = model.quest_id
    at = btn.action_type
    av = btn.action_value.strip()

    if at == "accept":
        return f"bypass -h npc?QuestEvent {qid} quest_accept"

    elif at == "goto":
        fname = av if av.endswith(".htm") else av + ".htm"
        event = f"goto_{av.replace('.htm', '')}"
        return f"bypass -h npc?QuestEvent {qid} {event}"

    elif at == "custom":
        return f"bypass -h npc?QuestEvent {qid} {av}" if av else ""

    elif at == "next_cond":
        return f"bypass -h npc?QuestEvent {qid} {av}" if av else ""

    elif at == "close":
        return "bypass -h npc?bypass_close"

    return ""


def get_all_files(model: QuestModel) -> dict[str, str]:
    """
    Возвращает словарь {filename_without_dir: html_content}
    для всех страниц диалогов.
    """
    result = {}
    for i, page in enumerate(model.pages):
        fname = page.file_name or model.get_default_page_name(i)
        if not fname.endswith(".htm"):
            fname += ".htm"
        result[fname] = generate_html(page, model)
    return result


