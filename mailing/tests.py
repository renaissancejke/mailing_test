import tempfile
from pathlib import Path
from unittest.mock import patch
from django.test import TestCase
from django.core.management import call_command
from openpyxl import Workbook
from mailing.models import EmailMessage
from mailing.utils import send_email

class UtilsTestCase(TestCase):
    @patch('mailing.utils.sleep')
    @patch('builtins.print')
    def test_send_email_calls_sleep_and_print(self, mock_print, mock_sleep):
        send_email('test@example.com', 'Subject', 'Message')
        mock_sleep.assert_called_once()
        mock_print.assert_called_once_with("Send EMAIL to test@example.com: subject='Subject', message='Message'")

class ModelTestCase(TestCase):
    def test_create_email_message(self):
        msg = EmailMessage.objects.create(
            external_id='ext123',
            user_id='user1',
            email='user@example.com',
            subject='Hello',
            message='World'
        )
        self.assertEqual(msg.status, 'pending')
        self.assertIsNotNone(msg.created_at)

    def test_external_id_unique(self):
        EmailMessage.objects.create(external_id='uniq', email='a@b.com', subject='s', message='m')
        with self.assertRaises(Exception):
            EmailMessage.objects.create(external_id='uniq', email='b@c.com', subject='s2', message='m2')

class ImportCommandTestCase(TestCase):
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
        self.file_path = Path(self.temp_file.name)
        self.temp_file.close()

    def tearDown(self):
        try:
            if self.file_path.exists():
                self.file_path.unlink(missing_ok=True)
        except PermissionError:
            pass

    def create_test_xlsx(self, rows):
        wb = Workbook()
        ws = wb.active
        ws.append(['external_id', 'user_id', 'email', 'subject', 'message'])
        for row in rows:
            ws.append(row)
        wb.save(self.file_path)
        wb.close()

    @patch('mailing.management.commands.import_newsletters.send_email')
    def test_import_success(self, mock_send):
        rows = [
            ('ext1', 'u1', 'test1@example.com', 'Subj1', 'Msg1'),
            ('ext2', 'u2', 'test2@example.com', 'Subj2', 'Msg2'),
        ]
        self.create_test_xlsx(rows)

        call_command('import_newsletters', str(self.file_path))

        self.assertEqual(EmailMessage.objects.count(), 2)
        self.assertEqual(EmailMessage.objects.filter(status='sent').count(), 2)
        self.assertEqual(mock_send.call_count, 2)

    @patch('mailing.management.commands.import_newsletters.send_email')
    def test_import_skip_duplicate(self, mock_send):
        EmailMessage.objects.create(
            external_id='ext1', email='old@example.com', subject='old', message='old'
        )
        rows = [('ext1', 'u1', 'new@example.com', 'New', 'Msg')]
        self.create_test_xlsx(rows)

        call_command('import_newsletters', str(self.file_path))

        self.assertEqual(EmailMessage.objects.count(), 1)
        mock_send.assert_not_called()

    @patch('mailing.management.commands.import_newsletters.send_email')
    def test_import_invalid_email(self, mock_send):
        rows = [('ext1', 'u1', 'not-an-email', 'Subj', 'Msg')]
        self.create_test_xlsx(rows)

        call_command('import_newsletters', str(self.file_path))

        self.assertEqual(EmailMessage.objects.count(), 0)
        mock_send.assert_not_called()

    def test_missing_columns(self):
        wb = Workbook()
        ws = wb.active
        ws.append(['external_id', 'user_id', 'email'])
        wb.save(self.file_path)
        wb.close()

        with self.assertRaises(Exception):
            call_command('import_newsletters', str(self.file_path))
