# callcentre — аналитика колл-центра (Asterisk)

Сбор и анализ данных колл-центра на базе Asterisk: подключение к AMI, обработка событий звонков, запись CDR/CEL в БД и построение статистики. Включает вспомогательный Telegram-бот.

## Файлы

- `call_center.py` — основной сбор: подключение к Asterisk (panoramisk), обработка событий, модели SQLAlchemy, запись в PostgreSQL.
- `AMI_aster.py` — работа с AMI (`pyami_asterisk`): сбор данных об агентах и событиях.
- `mysql_graf.py` — описания таблиц `cdr_table`, `cel_table` (MySQL).
- `bd_graf.py`, `bd_graf_stat.py` — построение графиков и статистики по БД.
- `priem.py` — обработка приёма звонков.
- `word_nesk_v_odin.py` — объединение нескольких Word-документов в один.
- `bot_dob/` — вспомогательный Telegram-бот (`bot_dob.py`, `reg.py`, `config.py`).
- `фывфы.py` — черновой скрипт (имя-заглушка; рекомендуется удалить или переименовать).

## Технологии

panoramisk, pyami_asterisk, SQLAlchemy (PostgreSQL + MySQL/JSONB), pandas, matplotlib, python-docx.

## Запуск

```bash
pip install panoramisk pyami-asterisk sqlalchemy psycopg2-binary pandas matplotlib python-docx
# настройте подключения к Asterisk/БД через .env
python call_center.py
```

## Замечания

- Проект работает с двумя БД (PostgreSQL для данных, схемы CDR/CEL из MySQL).
- Параметры подключения вынесите в `.env`.


## Зависимости

Зависимости проекта вынесены в `requirements.txt`. Установка:

```bash
pip install -r requirements.txt
```
