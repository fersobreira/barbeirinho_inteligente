"""
Sinais do app services.

Quando a duração de um serviço é alterada, atualiza automaticamente
o horário de término (end_time) de todos os agendamentos futuros
com status pendente ou confirmado.
"""

from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from datetime import date as date_type


@receiver(pre_save, sender='services.Service')
def capture_old_duration(sender, instance, **kwargs):
    """Captura a duração antiga antes de salvar para comparar depois."""
    if instance.pk:
        try:
            old = sender.objects.get(pk=instance.pk)
            instance._old_duration = old.duration_minutes
        except sender.DoesNotExist:
            instance._old_duration = None
    else:
        instance._old_duration = None


@receiver(post_save, sender='services.Service')
def update_future_bookings_duration(sender, instance, created, **kwargs):
    """
    Se a duração do serviço mudou, recalcula end_time de todos os
    agendamentos futuros (pending/confirmed) com este serviço.
    """
    if created:
        return  # Serviço novo não tem agendamentos ainda

    old_duration = getattr(instance, '_old_duration', None)
    if old_duration is None or old_duration == instance.duration_minutes:
        return  # Duração não mudou

    from bookings.models import Booking
    from schedules.services import calculate_end_time

    today = date_type.today()
    future_bookings = Booking.objects.filter(
        service=instance,
        date__gte=today,
        status__in=[Booking.STATUS_PENDING, Booking.STATUS_CONFIRMED],
    )

    updated = 0
    for booking in future_bookings:
        new_end = calculate_end_time(booking.start_time, instance.duration_minutes)
        if new_end != booking.end_time:
            booking.end_time = new_end
            booking.save(update_fields=['end_time', 'updated_at'])
            updated += 1

    if updated:
        print(f'[services.signals] Serviço "{instance.name}": {updated} agendamento(s) atualizado(s) '
              f'(duração: {old_duration}→{instance.duration_minutes} min)')
