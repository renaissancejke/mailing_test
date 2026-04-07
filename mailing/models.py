from django.db import models
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

class EmailMessage(models.Model):
    STATUS_CHOICES = [
        ('pending', 'В ожидании'),
        ('sent', 'Отправлено'),
        ('failed', 'Ошибка'),
    ]

    external_id = models.CharField(max_length=255, unique=True, verbose_name='Внешний ID')
    user_id = models.CharField(max_length=255, blank=True, verbose_name='ID пользователя')
    email = models.EmailField(verbose_name='Email получателя')
    subject = models.CharField(max_length=255, verbose_name='Тема')
    message = models.TextField(verbose_name='Текст письма')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Email сообщение'
        verbose_name_plural = 'Email сообщения'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.external_id} - {self.email}'