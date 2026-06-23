from django.db import models
from django.contrib.auth.models import User
from barbers.models import Barber


class WorkingHour(models.Model):
    """Horários de trabalho de um barbeiro por dia da semana."""

    WEEKDAY_CHOICES = [
        (0, 'Segunda-feira'),
        (1, 'Terça-feira'),
        (2, 'Quarta-feira'),
        (3, 'Quinta-feira'),
        (4, 'Sexta-feira'),
        (5, 'Sábado'),
        (6, 'Domingo'),
    ]

    barber = models.ForeignKey(
        Barber, on_delete=models.CASCADE,
        related_name='working_hours', verbose_name='Barbeiro'
    )
    weekday = models.IntegerField('Dia da semana', choices=WEEKDAY_CHOICES)
    start_time = models.TimeField('Início')
    end_time = models.TimeField('Fim')
    break_start = models.TimeField('Início do intervalo', blank=True, null=True)
    break_end = models.TimeField('Fim do intervalo', blank=True, null=True)
    active = models.BooleanField('Ativo', default=True)

    class Meta:
        verbose_name = 'Horário de Trabalho'
        verbose_name_plural = 'Horários de Trabalho'
        unique_together = ['barber', 'weekday']
        ordering = ['barber', 'weekday']

    def __str__(self):
        return f'{self.barber} - {self.get_weekday_display()}'


class BlockedTime(models.Model):
    """Bloqueio de horário específico de um barbeiro."""

    barber = models.ForeignKey(
        Barber, on_delete=models.CASCADE,
        related_name='blocked_times', verbose_name='Barbeiro'
    )
    date = models.DateField('Data')
    start_time = models.TimeField('Início')
    end_time = models.TimeField('Fim')
    reason = models.CharField('Motivo', max_length=255, blank=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name='blocked_times_created', verbose_name='Criado por'
    )
    created_at = models.DateTimeField('Criado em', auto_now_add=True)

    class Meta:
        verbose_name = 'Horário Bloqueado'
        verbose_name_plural = 'Horários Bloqueados'
        ordering = ['date', 'start_time']

    def __str__(self):
        return f'{self.barber} - {self.date} {self.start_time}-{self.end_time}'
