from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from datetime import date as date_type

from .models import Customer
from .forms import CustomerForm
from bookings.models import Booking


def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required
def customer_list(request):
    """Lista de clientes com busca e estatísticas."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    search = request.GET.get('q', '').strip()
    customers = Customer.objects.all()

    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(phone__icontains=search) |
            Q(email__icontains=search)
        )

    # Sincroniza clientes que ainda não têm cadastro (vindos de agendamentos)
    _sync_customers_from_bookings()

    customers = Customer.objects.all()
    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(phone__icontains=search) |
            Q(email__icontains=search)
        )

    # Anota quantidade de agendamentos por cliente (via phone matching)
    customer_data = []
    for c in customers:
        bookings_count = Booking.objects.filter(customer_phone=c.phone).count()
        last_visit = Booking.objects.filter(
            customer_phone=c.phone,
            status=Booking.STATUS_COMPLETED
        ).order_by('-date').values_list('date', flat=True).first()
        customer_data.append({
            'customer': c,
            'bookings_count': bookings_count,
            'last_visit': last_visit,
        })

    return render(request, 'customers/list.html', {
        'customer_data': customer_data,
        'search': search,
        'total': len(customer_data),
        'today': date_type.today(),
    })


@login_required
def customer_detail(request, pk):
    """Detalhe do cliente com histórico de agendamentos."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    customer = get_object_or_404(Customer, pk=pk)
    history = customer.booking_history()

    return render(request, 'customers/detail.html', {
        'customer': customer,
        'history': history,
    })


@login_required
def customer_create(request):
    """Cadastrar novo cliente manualmente."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save()
            messages.success(request, f'Cliente {customer.name} cadastrado!')
            return redirect('customers:detail', pk=customer.pk)
    else:
        form = CustomerForm()

    return render(request, 'customers/form.html', {'form': form, 'title': 'Novo Cliente'})


@login_required
def customer_edit(request, pk):
    """Editar dados de um cliente."""
    if not is_admin(request.user):
        return redirect('dashboard:barber')

    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente atualizado!')
            return redirect('customers:detail', pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)

    return render(request, 'customers/form.html', {
        'form': form,
        'title': f'Editar — {customer.name}',
        'customer': customer,
    })


def _sync_customers_from_bookings():
    """
    Cria registros de Customer para clientes que agendaram via site
    mas ainda não têm cadastro. Compatível com SQLite e PostgreSQL.
    """
    from bookings.models import Booking

    existing_phones = set(Customer.objects.values_list('phone', flat=True))

    # Busca todos os agendamentos e filtra por telefone único em Python
    # (distinct on field não é suportado pelo SQLite)
    bookings = (
        Booking.objects
        .exclude(customer_phone__in=existing_phones)
        .values('customer_phone', 'customer_name', 'customer_email')
        .order_by('customer_phone', '-created_at')
    )

    new_customers = []
    seen = set()
    for b in bookings:
        phone = b['customer_phone']
        if phone and phone not in seen:
            seen.add(phone)
            new_customers.append(Customer(
                name=b['customer_name'],
                phone=phone,
                email=b.get('customer_email', ''),
            ))

    if new_customers:
        Customer.objects.bulk_create(new_customers, ignore_conflicts=True)
