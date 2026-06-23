from django.db import models
from django.contrib.auth.models import User
from barbers.models import Barber
from services.models import Service


class Booking(models.Model):
    """Agendamento de cliente."""

    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_COMPLETED = 'completed'
    STATUS_NO_SHOW = 'no_show'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendente'),
        (STATUS_CONFIRMED, 'Confirmado'),
        (STATUS_CANCELLED, 'Cancelado'),
        (STATUS_COMPLETED, 'Concluído'),
        (STATUS_NO_SHOW, 'Não compareceu'),
    ]

    SOURCE_WEB = 'web'
    SOURCE_ADMIN = 'admin'
    SOURCE_BARBER = 'barber'
    SOURCE_AI_CHAT = 'ai_chat'
    SOURCE_WHATSAPP = 'whatsapp'

    SOURCE_CHOICES = [
        (SOURCE_WEB, 'Site'),
        (SOURCE_ADMIN, 'Admin'),
        (SOURCE_BARBER, 'Barbeiro'),
        (SOURCE_AI_CHAT, 'Chat IA'),
        (SOURCE_WHATSAPP, 'WhatsApp'),
    ]

    customer_name = models.CharField('Nome do cliente', max_length=150)
    customer_phone = models.CharField('Telefone/WhatsApp', max_length=20)
    customer_email = models.EmailField('E-mail', blank=True)
    barber = models.ForeignKey(
        Barber, on_delete=models.CASCADE,
        related_name='bookings', verbose_name='Barbeiro'
    )
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE,
        related_name='bookings', verbose_name='Serviço'
    )
    date = models.DateField('Data')
    start_time = models.TimeField('Horário de início')
    end_time = models.TimeField('Horário de fim')
    status = models.CharField(
        'Status', max_length=20,
        choices=STATUS_CHOICES, default=STATUS_PENDING
    )
    notes = models.TextField('Observações', blank=True)
    source = models.CharField(
        'Origem', max_length=20,
        choices=SOURCE_CHOICES, default=SOURCE_WEB
    )
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='bookings_created', verbose_name='Criado por'
    )
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Agendamento'
        verbose_name_plural = 'Agendamentos'
        ordering = ['date', 'start_time']

    def __str__(self):
        return f'{self.customer_name} - {self.date} {self.start_time} ({self.barber})'
