from django.db import models


class BusinessSettings(models.Model):
    """Configurações gerais da barbearia."""

    name = models.CharField('Nome', max_length=100)
    logo = models.ImageField('Logo', upload_to='business/', blank=True, null=True)
    address = models.CharField('Endereço', max_length=255, blank=True)
    phone = models.CharField('Telefone', max_length=20, blank=True)
    whatsapp = models.CharField('WhatsApp', max_length=20, blank=True)
    instagram = models.CharField('Instagram', max_length=100, blank=True)
    opening_time = models.TimeField('Abertura', default='09:00')
    closing_time = models.TimeField('Fechamento', default='19:00')
    appointment_interval_minutes = models.PositiveIntegerField(
        'Intervalo entre horários (min)', default=30
    )
    default_timezone = models.CharField(
        'Fuso horário', max_length=50, default='America/Sao_Paulo'
    )
    active = models.BooleanField('Ativo', default=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Configurações da Barbearia'
        verbose_name_plural = 'Configurações da Barbearia'

    def __str__(self):
        return self.name

    @classmethod
    def get_settings(cls):
        """Retorna a instância de configurações ou cria uma padrão."""
        obj, _ = cls.objects.get_or_create(
            pk=1,
            defaults={'name': 'Barbearia Prime'}
        )
        return obj
