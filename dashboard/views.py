from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from barbers.models import Barber
from barbers.forms import BarberForm
from services.models import Service
from services.forms import ServiceForm
from business.models import BusinessSettings
from business.forms import BusinessSettingsForm
from bookings.models import Booking
from schedules.models import WorkingHour, BlockedTime
from bookings.forms import BlockedTimeForm


def is_admin(user):
    return user.is_staff or user.is_superuser


def get_barber_or_none(user):
    try:
        return user.barber_profile
    except Exception:
        return None


@login_required
def redirect_to_panel(request):
    """Redireciona para o painel correto conforme tipo de usuário."""
    if is_admin(request.user):
        return redirect('dashboard:admin_home')
    barber = get_barber_or_none(request.user)
    if barber:
        return redirect('dashboard:barber')
    return redirect('core:home')


# ── Painel do Barbeiro ─────────────────────────────────────────────────────────

@login_required
def barber_panel(request):
    """Painel principal do barbeiro logado."""
    barber = get_barber_or_none(request.user)
    if not barber and not is_admin(request.user):
        messages.error(request, 'Perfil de barbeiro não encontrado.')
        return redirect('core:home')

    today = date.today()

    if is_admin(request.user) and not barber:
        # Admin sem perfil de barbeiro vê painel admin
        return redirect('dashboard:admin_home')

    bookings_today = Booking.objects.filter(
        barber=barber, date=today
    ).exclude(status=Booking.STATUS_CANCELLED).order_by('start_time')

    upcoming = Booking.objects.filter(
        barber=barber, date__gt=today
    ).exclude(status__in=[Booking.STATUS_CANCELLED, Booking.STATUS_COMPLETED]
    ).order_by('date', 'start_time')[:10]

    return render(request, 'dashboard/barber/panel.html', {
        'barber': barber,
        'bookings_today': bookings_today,
        'upcoming': upcoming,
        'today': today,
        'status_choices': Booking.STATUS_CHOICES,
    })


@login_required
def barber_schedule(request):
    """Agenda semanal do barbeiro."""
    barber = get_barber_or_none(request.user)
    if not barber:
        return redirect('dashboard:redirect')

    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_days = [week_start + timedelta(days=i) for i in range(7)]

    bookings = Booking.objects.filter(
        barber=barber,
        date__range=[week_days[0], week_days[-1]]
    ).exclude(status=Booking.STATUS_CANCELLED).order_by('date', 'start_time')

    bookings_by_day = {}
    for d in week_days:
        bookings_by_day[d] = [b for b in bookings if b.date == d]

    return render(request, 'dashboard/barber/schedule.html', {
        'barber': barber,
        'week_days': week_days,
        'bookings_by_day': bookings_by_day,
        'today': today,
    })


@login_required
def barber_blocked_times(request):
    """Gerenciar bloqueios de horário do barbeiro."""
    barber = get_barber_or_none(request.user)
    if not barber:
        return redirect('dashboard:redirect')

    if not barber.can_manage_own_schedule and not is_admin(request.user):
        messages.error(request, 'Sem permissão para gerenciar horários.')
        return redirect('dashboard:barber')

    if request.method == 'POST':
        form = BlockedTimeForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            BlockedTime.objects.create(
                barber=barber,
                date=d['date'],
                start_time=d['start_time'],
                end_time=d['end_time'],
                reason=d.get('reason', ''),
                created_by=request.user,
            )
            messages.success(request, 'Horário bloqueado com sucesso!')
            return redirect('dashboard:barber_blocked_times')
    else:
        form = BlockedTimeForm()

    blocked = BlockedTime.objects.filter(barber=barber, date__gte=date.today()).order_by('date', 'start_time')

    return render(request, 'dashboard/barber/blocked_times.html', {
        'barber': barber,
        'form': form,
        'blocked_times': blocked,
    })


@login_required
def barber_remove_block(request, pk):
    """Remove um bloqueio de horário."""
    block = get_object_or_404(BlockedTime, pk=pk)
    barber = get_barber_or_none(request.user)

    if not (is_admin(request.user) or (barber and block.barber == barber)):
        messages.error(request, 'Sem permissão.')
        return redirect('dashboard:barber_blocked_times')

    block.delete()
    messages.success(request, 'Bloqueio removido.')
    return redirect('dashboard:barber_blocked_times')


# ── Painel Admin ───────────────────────────────────────────────────────────────

@login_required
def admin_home(request):
    """Dashboard principal do admin."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    today = date.today()
    bookings_today = Booking.objects.filter(date=today).exclude(status=Booking.STATUS_CANCELLED)
    total_today = bookings_today.count()

    # Faturamento estimado do dia
    revenue_today = sum(
        b.service.price for b in bookings_today
        if b.status in [Booking.STATUS_CONFIRMED, Booking.STATUS_COMPLETED]
    )

    # Agendamentos por barbeiro hoje
    barbers = Barber.objects.filter(active=True)
    barber_stats = []
    for b in barbers:
        count = bookings_today.filter(barber=b).count()
        barber_stats.append({'barber': b, 'count': count})

    upcoming = Booking.objects.filter(
        date=today
    ).exclude(status__in=[Booking.STATUS_CANCELLED, Booking.STATUS_COMPLETED]
    ).order_by('start_time').select_related('barber', 'service')[:15]

    return render(request, 'dashboard/admin/home.html', {
        'total_today': total_today,
        'revenue_today': revenue_today,
        'barber_stats': barber_stats,
        'upcoming': upcoming,
        'today': today,
    })


# ── CRUD Barbeiros ─────────────────────────────────────────────────────────────

@login_required
def admin_barbers_list(request):
    if not is_admin(request.user):
        return redirect('dashboard:barber')
    barbers = Barber.objects.select_related('user').all()
    return render(request, 'dashboard/admin/barbers.html', {'barbers': barbers})


@login_required
def admin_barber_create(request):
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        form = BarberForm(request.POST, request.FILES)

        errors = []
        if not username:
            errors.append('Usuário é obrigatório.')
        elif User.objects.filter(username=username).exists():
            errors.append('Este nome de usuário já existe.')
        if not password or len(password) < 6:
            errors.append('Senha deve ter pelo menos 6 caracteres.')

        if form.is_valid() and not errors:
            user = User.objects.create_user(username=username, password=password)
            barber = form.save(commit=False)
            barber.user = user
            barber.save()
            messages.success(request, f'Barbeiro {barber.public_name} criado!')
            return redirect('dashboard:admin_barbers')
        else:
            for e in errors:
                messages.error(request, e)
    else:
        form = BarberForm()

    return render(request, 'dashboard/admin/barber_form.html', {'form': form, 'title': 'Novo Barbeiro'})


@login_required
def admin_barber_edit(request, pk):
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    barber = get_object_or_404(Barber, pk=pk)
    if request.method == 'POST':
        form = BarberForm(request.POST, request.FILES, instance=barber)
        if form.is_valid():
            form.save()
            messages.success(request, 'Barbeiro atualizado!')
            return redirect('dashboard:admin_barbers')
    else:
        form = BarberForm(instance=barber)

    return render(request, 'dashboard/admin/barber_form.html', {'form': form, 'title': 'Editar Barbeiro', 'barber': barber})


@login_required
def admin_barber_toggle(request, pk):
    if not is_admin(request.user):
        return redirect('dashboard:barber')
    barber = get_object_or_404(Barber, pk=pk)
    barber.active = not barber.active
    barber.save()
    status = 'ativado' if barber.active else 'desativado'
    messages.success(request, f'Barbeiro {barber.public_name} {status}.')
    return redirect('dashboard:admin_barbers')


# ── CRUD Serviços ──────────────────────────────────────────────────────────────

@login_required
def admin_services_list(request):
    if not is_admin(request.user):
        return redirect('dashboard:barber')
    services = Service.objects.all()
    return render(request, 'dashboard/admin/services.html', {'services': services})


@login_required
def admin_service_create(request):
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Serviço criado!')
            return redirect('dashboard:admin_services')
    else:
        form = ServiceForm()

    return render(request, 'dashboard/admin/service_form.html', {'form': form, 'title': 'Novo Serviço'})


@login_required
def admin_service_edit(request, pk):
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    service = get_object_or_404(Service, pk=pk)
    if request.method == 'POST':
        form = ServiceForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'Serviço atualizado!')
            return redirect('dashboard:admin_services')
    else:
        form = ServiceForm(instance=service)

    return render(request, 'dashboard/admin/service_form.html', {'form': form, 'title': 'Editar Serviço'})


@login_required
def admin_service_toggle(request, pk):
    if not is_admin(request.user):
        return redirect('dashboard:barber')
    service = get_object_or_404(Service, pk=pk)
    service.active = not service.active
    service.save()
    status = 'ativado' if service.active else 'desativado'
    messages.success(request, f'Serviço {service.name} {status}.')
    return redirect('dashboard:admin_services')


# ── Configurações da Barbearia ─────────────────────────────────────────────────

@login_required
def admin_settings(request):
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    business = BusinessSettings.get_settings()
    if request.method == 'POST':
        form = BusinessSettingsForm(request.POST, request.FILES, instance=business)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configurações salvas!')
            return redirect('dashboard:admin_settings')
    else:
        form = BusinessSettingsForm(instance=business)

    return render(request, 'dashboard/admin/settings.html', {'form': form})
