markdown
# Импорт рассылок из XLSX

Django‑приложение для импорта email‑рассылок из файлов XLSX с последующей отправкой писем.  
Каждая строка файла – одно письмо. Первая строка – заголовки колонок.

## Требования

- Python 3.10+
- Django 4.2+
- SQLite (по умолчанию) или PostgreSQL

## Установка и подготовка

1. **Клонируйте репозиторий**
   ```bash
   git clone <url репозитория>
   cd newsletter_project

Создайте виртуальное окружение

```bash
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows
Установите зависимости
```

```bash
pip install -r requirements.txt
Выполните миграции
```

```bash
python manage.py makemigrations mailing
python manage.py migrate
```

Запустите скрипт:

```bash
python create_test_xlsx.py
```

Запуск команды импорта

```bash
python manage.py import_newsletters test.xlsx
```

Пример вывода:

text
Send EMAIL to test1@example.com: subject='Привет', message='Текст письма 1'
(пауза 5-20 секунд)
Send EMAIL to test2@example.com: subject='Новости', message='Текст письма 2'
(пауза 5-20 секунд)
Обработано строк: 3
Создано записей: 2
Пропущено (дубликат external_id): 0
Ошибочных строк: 1

Проверка в админке (опционально)
Создайте суперпользователя:

```bash
python manage.py createsuperuser
```

Запустите сервер:

```bash
python manage.py runserver
```

Перейдите на http://127.0.0.1:8000/admin, войдите и откройте раздел Mailing → Email сообщения.

Проверка защиты от дубликатов
Повторно запустите ту же команду:

```bash
python manage.py import_newsletters test.xlsx
```

Ожидаемый вывод:

text
Обработано строк: 3
Создано записей: 0
Пропущено (дубликат external_id): 2
Ошибочных строк: 1

Запуск тестов

```bash
python manage.py test mailing
```