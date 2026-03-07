from PySide6.QtWidgets import QWidget, QVBoxLayout, QTextBrowser, QLabel
from PySide6.QtCore import Qt

FAQ_HTML = """
<style>
  body { color: #cdd6f4; font-family: 'Segoe UI', Arial; font-size: 13px; }
  h1 { color: #89b4fa; font-size: 18px; margin-bottom: 4px; }
  h2 { color: #cba6f7; font-size: 14px; margin-top: 18px; margin-bottom: 4px; border-bottom: 1px solid #45475a; }
  h3 { color: #89dceb; font-size: 13px; margin-top: 12px; margin-bottom: 2px; }
  code { background-color: #313244; color: #a6e3a1; padding: 1px 5px; border-radius: 3px; font-family: Consolas, monospace; }
  pre  { background-color: #313244; color: #a6e3a1; padding: 10px; border-radius: 5px;
         font-family: Consolas, monospace; font-size: 12px; border: 1px solid #45475a; }
  .warn { color: #f9e2af; }
  .tip  { color: #a6e3a1; }
  .note { color: #89b4fa; }
  ul { margin-left: 20px; }
  li { margin-bottom: 4px; }
</style>

<h1>❓ FAQ — L2 Quest Adder</h1>
<p>Добро пожаловать! Это руководство объяснит тебе всё, что нужно знать для создания квеста.</p>

<h2>🚀 Быстрый старт — за 5 шагов</h2>
<ol>
  <li><b>Вкладка ⚙️ Квест</b> — заполни ID, название и тип квеста</li>
  <li><b>Вкладка 🧑 НПЦ</b> — добавь стартовых НПЦ и, если нужно, мобов для убийства</li>
  <li><b>Вкладка 💬 Диалоги</b> — создай страницы диалогов и добавь кнопки к ним</li>
  <li><b>Вкладка 🏆 Награды</b> — настрой XP, SP, Adena и предметы</li>
  <li><b>Вкладка 🚀 Генерация</b> — обнови превью, укажи папку, нажми «Сгенерировать»</li>
</ol>

<h2>⚙️ Параметры квеста</h2>
<h3>ID квеста</h3>
<p>Уникальный числовой ID. Занятые диапазоны в стандартной L2:</p>
<ul>
  <li>1–999 — стандартные квесты</li>
  <li>10000–10600 — квесты Gracia/GoD</li>
  <li class="tip">✅ Рекомендую для кастомных: <b>1000–1100</b> или <b>20000+</b></li>
</ul>

<h3>Тип повторения</h3>
<ul>
  <li><code>ONETIME</code> — одноразовый (берётся только один раз навсегда)</li>
  <li><code>REPEATABLE</code> — повторяемый (можно взять снова после сдачи)</li>
  <li><code>DAILY</code> — ежедневный (сбрасывается раз в день)</li>
</ul>

<h3>Тип пати</h3>
<ul>
  <li><code>PARTY_NONE</code> — только сам игрок</li>
  <li><code>PARTY_ONE</code> — один рандомный член пати</li>
  <li><code>PARTY_ALL</code> — все члены пати в радиусе</li>
</ul>

<h2>🧑 НПЦ</h2>
<h3>Стартовые НПЦ</h3>
<p>НПЦ, при разговоре с которым показывается первый диалог квеста.
Можно добавить несколько — квест будет доступен у всех.</p>
<pre>addStartNpc(30008, 30017, 30370);</pre>

<h3>Мобы для убийства</h3>
<p>Каждый моб имеет:</p>
<ul>
  <li><b>ID моба</b> — NPC ID из базы данных</li>
  <li><b>Переменная</b> — имя счётчика (напр. <code>kills</code>). Используй разные имена если мобов несколько!</li>
  <li><b>Кол-во</b> — сколько нужно убить</li>
</ul>
<p>В UI квеста игрок видит прогресс убийств (пакет <code>ExQuestNpcLogList</code>).</p>

<h2>💬 Диалоги и кнопки</h2>
<h3>Как работают страницы (cond)</h3>
<ul>
  <li><b>Страница 1</b> → показывается когда <code>cond == 0</code> (квест ещё не взят)</li>
  <li><b>Страница 2</b> → показывается когда <code>cond == 1</code> (квест взят, в процессе)</li>
  <li><b>Страница 3</b> → <code>cond == 2</code>, и т.д.</li>
</ul>
<p class="note">📌 cond 0 — не взят, cond 1 — взят/в процессе, cond -1 — завершён (ONETIME)</p>

<h3>Типы кнопок</h3>
<ul>
  <li><b>Принять квест</b> — ивент <code>quest_accept</code>, устанавливает <code>cond = 1</code></li>
  <li><b>Перейти на страницу</b> — открывает другой HTM файл</li>
  <li><b>Следующий этап</b> — увеличивает cond на 1</li>
  <li><b>Кастомный ивент</b> — ты сам пишешь обработчик в <code>onEvent()</code></li>
  <li><b>Закрыть диалог</b> — закрывает окно без действий</li>
</ul>

<h3>HTML теги в тексте диалога</h3>
<p>В тексте диалога можно использовать базовые HTML теги:</p>
<pre>&lt;font color="LEVEL"&gt;подсвеченный текст&lt;/font&gt;
&lt;font color="00FF00"&gt;зелёный текст&lt;/font&gt;
&lt;br&gt; — перенос строки (добавляется автоматически)</pre>

<h2>🏆 Награды</h2>
<p>Награды выдаются методом <code>finishQuest()</code> вместе со всеми вызовами <code>giveItems()</code>.</p>
<ul>
  <li><b>Рейт аден</b> — умножает аден на <code>RateQuestsReward</code> из конфига сервера</li>
  <li><b>Рейт предмета</b> — аналогично для предметов</li>
  <li>ID аден = <b>57</b></li>
</ul>

<h2>🗂️ Структура генерируемых файлов</h2>
<pre>output/
├── scripts/quests/
│   └── _10600_MyQuest.java        ← Java логика квеста
└── html/
    ├── en/quests/_10600_MyQuest/
    │   ├── npc_q10600_01.htm      ← Диалог 1 (cond 0)
    │   └── npc_q10600_02.htm      ← Диалог 2 (cond 1)
    └── ru/quests/_10600_MyQuest/
        └── ...                    ← Копия для русского языка</pre>

<p>Скопируй папку <code>scripts/</code> в <code>data/scripts/</code> и <code>html/</code> в <code>data/html/</code> на сервере.</p>

<h2>📌 Важно: NPCString.dat</h2>
<p class="warn">⚠️ Чтобы название квеста показывалось в диалоге у НПЦ, нужно добавить записи в клиентский файл <code>NPCString.dat</code>.</p>
<p>Формула ID строк:</p>
<pre>ID_квеста * 100 + состояние

Пример для квеста ID = 10600:
  State 1 (не взят):    1060001
  State 2 (в процессе): 1060002
  State 3 (завершён):   1060003</pre>
<p>Для квестов с ID >= 10000 формула иная:</p>
<pre>fStringId = ID - 5000   (для ID >= 10000)
Итоговый ID = fStringId * 100 + state

Пример для ID = 10600:
  fStringId = 10600 - 5000 = 5600
  State 2: 5600 * 100 + 2 = 560002</pre>

<h2>📋 Важно: QuestName.dat</h2>
<p class="warn">⚠️ Чтобы квест появился в журнале квестов игрока (книга квестов), нужно добавить запись в <code>QuestName.dat</code> на клиенте.</p>
<p>В файле прописывается ID квеста и его название. Без этого квест работает, но не отображается в UI-журнале.</p>

<h2>🔧 Деплой на сервер</h2>
<ol>
  <li>Скопируй <code>_10600_MyQuest.java</code> в <code>data/scripts/quests/</code></li>
  <li>Скопируй HTM файлы в <code>data/html/en/quests/</code> и <code>data/html/ru/quests/</code></li>
  <li>Перекомпилируй сервер (<code>COMPILE.bat</code>) или выполни реloadScripts</li>
  <li>Обнови клиентские dat файлы если нужно название в UI</li>
</ol>

<h2>💡 Полезные советы</h2>
<ul>
  <li>Сохраняй квест в файл (<b>File → Save</b>) чтобы не потерять работу</li>
  <li>Используй <b>Обновить превью</b> перед генерацией чтобы проверить код</li>
  <li>Имя Java-класса = <code>_{ID}_{Название}</code> — без пробелов!</li>
  <li>Для нескольких мобов используй разные имена переменных: <code>kills_mob1</code>, <code>kills_mob2</code></li>
  <li>Минимальный уровень = 1 — требований нет</li>
</ul>

<h2>📞 Поддержка</h2>
<p>Если нашёл баг или хочешь новую функцию — создай Issue на GitHub в репозитории проекта.</p>
"""


class TabFaq(QWidget):
    """Вкладка: FAQ и документация."""

    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("❓  FAQ — Часто задаваемые вопросы")
        title.setObjectName("label_title")
        root.addWidget(title)

        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(FAQ_HTML)
        root.addWidget(browser)


