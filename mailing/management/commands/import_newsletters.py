import sys
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from openpyxl import load_workbook
from mailing.models import EmailMessage
from mailing.utils import send_email

class Command(BaseCommand):
    help = 'Импорт рассылок из XLSX файла и отправка писем'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Путь к XLSX файлу')

    def handle(self, *args, **options):
        file_path = Path(options['file_path'])
        if not file_path.exists():
            raise CommandError(f'Файл {file_path} не найден')

        required_columns = {'external_id', 'user_id', 'email', 'subject', 'message'}

        wb = None
        try:
            wb = load_workbook(file_path, read_only=True)
            ws = wb.active

            headers = []
            for cell in ws[1]:
                if cell.value:
                    headers.append(str(cell.value).strip())
            if not required_columns.issubset(set(headers)):
                missing = required_columns - set(headers)
                raise CommandError(f'Отсутствуют обязательные колонки: {", ".join(missing)}')

            col_index = {col: idx for idx, col in enumerate(headers, start=1)}

            stats = {
                'processed': 0,
                'created': 0,
                'skipped': 0,
                'errors': 0,
            }

            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not any(row):
                    continue

                stats['processed'] += 1

                external_id = row[col_index['external_id'] - 1]
                user_id = row[col_index['user_id'] - 1]
                email = row[col_index['email'] - 1]
                subject = row[col_index['subject'] - 1]
                message = row[col_index['message'] - 1]

                if not external_id or not email or not subject or not message:
                    stats['errors'] += 1
                    self.stderr.write(f'Строка {row_idx}: пропущены обязательные поля')
                    continue

                try:
                    validate_email(email)
                except ValidationError:
                    stats['errors'] += 1
                    self.stderr.write(f'Строка {row_idx}: неверный email "{email}"')
                    continue

                if EmailMessage.objects.filter(external_id=external_id).exists():
                    stats['skipped'] += 1
                    continue

                try:
                    email_obj = EmailMessage(
                        external_id=external_id,
                        user_id=user_id or '',
                        email=email,
                        subject=subject,
                        message=message,
                        status='pending'
                    )
                    email_obj.full_clean()
                    email_obj.save()

                    send_email(email_obj.email, email_obj.subject, email_obj.message)

                    email_obj.status = 'sent'
                    email_obj.save(update_fields=['status'])
                    stats['created'] += 1
                except Exception as e:
                    stats['errors'] += 1
                    self.stderr.write(f'Строка {row_idx}: ошибка обработки - {e}')
                    if 'email_obj' in locals():
                        email_obj.status = 'failed'
                        email_obj.save(update_fields=['status'])

        except CommandError:
            raise
        except Exception as e:
            raise CommandError(f'Ошибка при обработке файла: {e}')
        finally:
            if wb:
                wb.close()

        self.stdout.write(self.style.SUCCESS(
            f'Обработано строк: {stats["processed"]}\n'
            f'Создано записей: {stats["created"]}\n'
            f'Пропущено (дубликат external_id): {stats["skipped"]}\n'
            f'Ошибочных строк: {stats["errors"]}'
        ))
