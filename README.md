# L2 Quest Adder

Инструмент для создания квестов для L2 серверов (L2Shrine / L2Pride совместимые сборки).

## Возможности

- Настройка ID, названия и типа квеста
- Добавление нескольких НПЦ для выдачи квеста
- Настройка мобов для убийства с счётчиком прогресса
- Визуальный редактор диалоговых страниц с кнопками
- Настройка наград (XP, SP, Adena, предметы)
- Генерация `.java` и `.htm` файлов одним кликом
- Сохранение/загрузка проекта квеста в `.l2quest` файл
- Тёмная тема интерфейса
- Подробный FAQ с инструкциями по деплою

## Быстрый запуск (из исходного кода)

```bash
git clone https://github.com/YOUR_USERNAME/L2QuestAdder.git
cd L2QuestAdder

pip install -r requirements.txt
python src/main.py
```

## Сборка .exe (Windows)

```bat
build.bat
```

Готовый файл появится в `dist/L2QuestAdder.exe`.

> **Требования:** Python 3.10+, pip

## Структура проекта

```
L2QuestAdder/
├── src/
│   ├── main.py              # Точка входа
│   ├── core/
│   │   ├── quest_model.py   # Модель данных квеста
│   │   ├── java_generator.py# Генератор Java кода
│   │   └── html_generator.py# Генератор HTML диалогов
│   ├── ui/
│   │   ├── main_window.py   # Главное окно
│   │   ├── tab_quest.py     # Вкладка: Квест
│   │   ├── tab_npcs.py      # Вкладка: НПЦ
│   │   ├── tab_dialogs.py   # Вкладка: Диалоги
│   │   ├── tab_rewards.py   # Вкладка: Награды
│   │   ├── tab_generate.py  # Вкладка: Генерация
│   │   ├── tab_faq.py       # Вкладка: FAQ
│   │   └── styles.py        # CSS тема
│   └── assets/
│       ├── icon.ico         # Иконка (генерируется)
│       └── create_icon.py   # Скрипт генерации иконки
├── requirements.txt
├── build.bat                # Сборка для Windows
├── build.sh                 # Сборка для Linux/Mac
└── .github/workflows/
    └── build.yml            # GitHub Actions CI/CD
```

## Как задеплоить квест на сервер

1. Скопируй `scripts/quests/_XXXX_QuestName.java` → `data/scripts/quests/`
2. Скопируй `html/en/quests/_XXXX_QuestName/` → `data/html/en/quests/`
3. Скопируй `html/ru/quests/_XXXX_QuestName/` → `data/html/ru/quests/`
4. Перекомпилируй сервер (`COMPILE.bat`)

### Для отображения в UI клиента

- **NPCString.dat** — прописать строки с ID `questId * 100 + state`
- **QuestName.dat** — прописать ID и название квеста

## GitHub Actions

При создании тега автоматически собирается `.exe` и публикуется в Releases:

```bash
git tag v1.0.0
git push origin v1.0.0
```

## Лицензия

MIT License

