"""
Serviço central de disponibilidade de horários.

Contém a função get_available_slots que é o coração do sistema de agendamento.
Usada tanto pelo fluxo web quanto pela IA.
"""

from datetime import datetime, date, time, timedelta
from typing import List

from barbers.models import Barber
from services.models import Service
from schedules.models import WorkingHour, BlockedTime
from bookings.models import Booking
from business.models import BusinessSettings


def get_available_slots(barber: Barber, service: Service, target_date: date) -> List[str]:
    """
    Retorna lista de horários disponíveis para um barbeiro/serviço/data.

    Considera:
    - Horário de trabalho do barbeiro (weekday)
    - Intervalo de almoço
    - Bloqueios específicos na data
    - Agendamentos existentes (status != cancelled)
    - Duração do serviço
    - Intervalo padrão configurado na barbearia

    Retorna lista de strings no formato 'HH:MM'.
    """
    settings = BusinessSettings.get_settings()
    interval = settings.appointment_interval_minutes

    # 1. Verificar se o barbeiro trabalha neste dia da semana
    weekday = target_date.weekday()  # 0 = segunda, 6 = domingo
    try:
        working_hour = WorkingHour.objects.get(
            barber=barber, weekday=weekday, active=True
        )
    except WorkingHour.DoesNotExist:
        return []  # Barbeiro não trabalha neste dia

    work_start = working_hour.start_time
    work_end = working_hour.end_time
    break_start = working_hour.break_start
    break_end = working_hour.break_end

    # 2. Buscar bloqueios do barbeiro na data
    blocked = BlockedTime.objects.filter(barber=barber, date=target_date)

    # 3. Buscar agendamentos existentes (exceto cancelados)
    existing_bookings = Booking.objects.filter(
        barber=barber,
        date=target_date,
    ).exclude(status=Booking.STATUS_CANCELLED)

    # 4. Gerar todos os slots possíveis dentro do expediente
    available = []
    duration = timedelta(minutes=service.duration_minutes)

    current = datetime.combine(target_date, work_start)
    end_of_work = datetime.combine(target_date, work_end)

    while current + duration <= end_of_work:
        slot_start = current.time()
        slot_end = (current + duration).time()

        # Verificar se está no intervalo de almoço
        if break_start and break_end:
            if _times_overlap(slot_start, slot_end, break_start, break_end):
                current += timedelta(minutes=interval)
                continue

        # Verificar se colide com algum bloqueio
        blocked_conflict = False
        for block in blocked:
            if _times_overlap(slot_start, slot_end, block.start_time, block.end_time):
                blocked_conflict = True
                break

        if blocked_conflict:
            current += timedelta(minutes=interval)
            continue

        # Verificar se colide com agendamento existente
        booking_conflict = False
        for booking in existing_bookings:
            if _times_overlap(slot_start, slot_end, booking.start_time, booking.end_time):
                booking_conflict = True
                break

        if not booking_conflict:
            available.append(slot_start.strftime('%H:%M'))

        current += timedelta(minutes=interval)

    return available


def _times_overlap(start1: time, end1: time, start2: time, end2: time) -> bool:
    """Verifica se dois intervalos de tempo se sobrepõem."""
    return start1 < end2 and end1 > start2


def check_slot_available(barber: Barber, service: Service, target_date: date, start_time: time) -> bool:
    """
    Verifica se um horário específico está disponível.
    Usado na validação de formulários e pela IA.
    """
    slots = get_available_slots(barber, service, target_date)
    return start_time.strftime('%H:%M') in slots


def calculate_end_time(start_time: time, duration_minutes: int) -> time:
    """Calcula o horário de término dado início e duração."""
    start_dt = datetime.combine(date.today(), start_time)
    end_dt = start_dt + timedelta(minutes=duration_minutes)
    return end_dt.time()
