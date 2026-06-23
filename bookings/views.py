import json
from datetime import date as date_type
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Booking
from .forms import BookingPublicForm, BookingAdminForm, BlockedTimeForm
from barbers.models import Barber
from services.models import Service
from schedules.models import BlockedTime
from schedules.services import get_available_slots, calculate_end_time


def booking_wizard(request):
    """Fluxo de agendamento público para clientes."""
    if request.method == 'POST':
        form = BookingPublicForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            booking = Booking.objects.create(
                customer_name=d['customer_name'],
                customer_phone=d['customer_phone'],
                customer_email=d.get('customer_email', ''),
                barber=d['barber'],
                service=d['service'],
                date=d['date'],
                start_time=d['start_time'],
                end_time=d['end_time'],
                status=Booking.STATUS_PENDING,
                notes=d.get('notes', ''),
                source=Booking.SOURCE_WEB,
            )
            return redirect('bookings:confirmed', pk=booking.pk)
        # Se inválido, mantém o form com erros
    else:
        form = BookingPublicForm()

    barbers = Barber.objects.filter(active=True)
    services = Service.objects.filter(active=True)

    return render(request, 'bookings/wizard.html', {
        'form': form,
        'barbers': barbers,
        'services': services,
        'today_str': date_type.today().isoformat(),
    })


def booking_confirmed(request, pk):
    """Página de confirmação do agendamento."""
    booking = get_object_or_404(Booking, pk=pk)
    return render(request, 'bookings/confirmed.html', {'booking': booking})


@require_GET
def available_slots_api(request):
    """
    API interna para buscar horários disponíveis via HTMX/JS.
    Parâmetros: barber_id, service_id, date (YYYY-MM-DD)
    """
    barber_id = request.GET.get('barber_id')
    service_id = request.GET.get('service_id')
    date_str = request.GET.get('date')

    if not all([barber_id, service_id, date_str]):
        return JsonResponse({'slots': []})

    try:
        barber = Barber.objects.get(pk=barber_id, active=True)
        service = Service.objects.get(pk=service_id, active=True)
        target_date = date_type.fromisoformat(date_str)
    except (Barber.DoesNotExist, Service.DoesNotExist, ValueError):
        return JsonResponse({'slots': []})

    slots = get_available_slots(barber, service, target_date)
    return JsonResponse({'slots': slots})


# ── Views protegidas para Admin ────────────────────────────────────────────────

def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required
def admin_bookings_list(request):
    """Lista de todos os agendamentos para o admin."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    bookings = Booking.objects.select_related('barber', 'service').order_by('-date', '-start_time')
    date_filter = request.GET.get('date')
    barber_filter = request.GET.get('barber')
    status_filter = request.GET.get('status')

    if date_filter:
        bookings = bookings.filter(date=date_filter)
    if barber_filter:
        bookings = bookings.filter(barber_id=barber_filter)
    if status_filter:
        bookings = bookings.filter(status=status_filter)

    barbers = Barber.objects.filter(active=True)
    return render(request, 'dashboard/admin/bookings.html', {
        'bookings': bookings,
        'barbers': barbers,
        'status_choices': Booking.STATUS_CHOICES,
        'date_filter': date_filter,
        'barber_filter': barber_filter,
        'status_filter': status_filter,
    })


@login_required
def admin_booking_create(request):
    """Cria agendamento manual pelo admin."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    if request.method == 'POST':
        form = BookingAdminForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.source = Booking.SOURCE_ADMIN
            booking.created_by = request.user
            booking.save()
            messages.success(request, 'Agendamento criado com sucesso!')
            return redirect('dashboard:admin_bookings')
    else:
        form = BookingAdminForm()

    return render(request, 'dashboard/admin/booking_form.html', {'form': form, 'title': 'Novo Agendamento'})


@login_required
def admin_booking_cancel(request, pk):
    """Cancela um agendamento."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    booking = get_object_or_404(Booking, pk=pk)
    booking.status = Booking.STATUS_CANCELLED
    booking.save()
    messages.success(request, 'Agendamento cancelado.')
    return redirect('dashboard:admin_bookings')


@login_required
def admin_booking_edit(request, pk):
    """Edita um agendamento completo, incluindo status e dados do cliente."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    booking = get_object_or_404(Booking, pk=pk)

    if request.method == 'POST':
        form = BookingAdminForm(request.POST, instance=booking)
        if form.is_valid():
            instance = form.save()
            messages.success(request, f'Agendamento #{instance.pk} atualizado!')
            return redirect('dashboard:admin_bookings')
    else:
        form = BookingAdminForm(instance=booking)

    return render(request, 'dashboard/admin/booking_edit.html', {
        'form': form,
        'booking': booking,
        'status_choices': Booking.STATUS_CHOICES,
        'title': f'Editar Agendamento #{booking.pk}',
    })


@login_required
def admin_booking_quick_status(request, pk, new_status):
    """Troca o status rapidamente sem abrir o formulário completo (POST)."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    booking = get_object_or_404(Booking, pk=pk)
    allowed = [s[0] for s in Booking.STATUS_CHOICES]
    if new_status in allowed:
        booking.status = new_status
        booking.save(update_fields=['status', 'updated_at'])
        messages.success(request, f'Status atualizado para "{booking.get_status_display()}".')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:admin_bookings'))


@login_required
def barber_update_booking_status(request, pk, new_status):
    """Barbeiro atualiza status do próprio agendamento."""
    booking = get_object_or_404(Booking, pk=pk)

    # Verifica permissão: admin ou o próprio barbeiro
    is_own_barber = hasattr(request.user, 'barber_profile') and request.user.barber_profile == booking.barber
    if not (is_admin(request.user) or is_own_barber):
        messages.error(request, 'Sem permissão para esta ação.')
        return redirect('dashboard:barber')

    allowed_statuses = [s[0] for s in Booking.STATUS_CHOICES]
    if new_status in allowed_statuses:
        booking.status = new_status
        booking.save()
        messages.success(request, 'Status atualizado.')

    return redirect('dashboard:barber')
