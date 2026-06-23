from django.db import models


class Customer(models.Model):
    """Cadastro de clientes da barbearia."""

    name = models.CharField('Nome', max_length=150)
    phone = models.CharField('WhatsApp', max_length=20, unique=True)
    email = models.EmailField('E-mail', blank=True)
    birthday = models.DateField('Data de aniversário', null=True, blank=True)
    notes = models.TextField('Observações internas', blank=True)
    created_at = models.DateTimeField('Cadastrado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} — {self.phone}'

    @property
    def whatsapp_url(self):
        """URL para abrir conversa no WhatsApp."""
        clean = self.phone.replace(' ', '').replace('(', '').replace(')', '').replace('-', '')
        if not clean.startswith('55'):
            clean = '55' + clean
        return f'https://wa.me/{clean}'

    def booking_history(self):
        """Retorna todos os agendamentos vinculados a este telefone."""
        from bookings.models import Booking
        return Booking.objects.filter(
            customer_phone=self.phone
        ).select_related('barber', 'service').order_by('-date', '-start_time')
