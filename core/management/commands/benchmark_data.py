"""
Comando de benchmark rápido para validar massa de dados de desenvolvimento.

Uso:
    python manage.py benchmark_data
    python manage.py benchmark_data --days 14
"""

from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db.models import Count, Min, Max

from barbers.models import Barber
from bookings.models import Booking
from customers.models import Customer
from services.models import Service


class Command(BaseCommand):
    help = 'Exibe métricas rápidas de volume e distribuição dos dados de agendamento'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Janela de dias para análise de ocupação (inclui passado e futuro).',
        )

    def handle(self, *args, **options):
        days = max(1, options['days'])
        today = date.today()
        start_date = today - timedelta(days=max(1, days // 3))
        end_date = start_date + timedelta(days=days - 1)

        self.stdout.write(self.style.MIGRATE_HEADING('\n📊 Benchmark de Dados (Barbearia Prime)\n'))

        total_barbers = Barber.objects.count()
        active_barbers = Barber.objects.filter(active=True).count()
        total_services = Service.objects.count()
        active_services = Service.objects.filter(active=True).count()
        total_customers = Customer.objects.count()
        total_bookings = Booking.objects.count()
        overall_range = Booking.objects.aggregate(first_date=Min('date'), last_date=Max('date'))

        window_bookings = Booking.objects.filter(date__range=(start_date, end_date))
        window_total = window_bookings.count()

        self.stdout.write(f'Barbeiros: {active_barbers} ativos / {total_barbers} total')
        self.stdout.write(f'Serviços: {active_services} ativos / {total_services} total')
        self.stdout.write(f'Clientes: {total_customers}')
        self.stdout.write(f'Agendamentos: {total_bookings} total')
        if overall_range['first_date'] and overall_range['last_date']:
            self.stdout.write(
                f"Intervalo global dos agendamentos: {overall_range['first_date']} até {overall_range['last_date']}"
            )
        self.stdout.write(f'Janela analisada: {start_date} até {end_date} ({days} dias)')
        self.stdout.write(f'Agendamentos na janela: {window_total}\n')

        self._print_status_distribution(window_bookings, window_total)
        self._print_source_distribution(window_bookings, window_total)
        self._print_barber_distribution(window_bookings)
        self._print_daily_throughput(window_bookings, days)

    def _print_status_distribution(self, window_bookings, window_total):
        self.stdout.write('Status na janela:')
        if window_total == 0:
            self.stdout.write('  - sem dados')
            return

        by_status = (
            window_bookings.values('status')
            .annotate(total=Count('id'))
            .order_by('-total')
        )

        for row in by_status:
            pct = (row['total'] * 100.0) / window_total
            self.stdout.write(f"  - {row['status']}: {row['total']} ({pct:.1f}%)")
        self.stdout.write('')

    def _print_source_distribution(self, window_bookings, window_total):
        self.stdout.write('Origem na janela:')
        if window_total == 0:
            self.stdout.write('  - sem dados')
            return

        by_source = (
            window_bookings.values('source')
            .annotate(total=Count('id'))
            .order_by('-total')
        )

        for row in by_source:
            pct = (row['total'] * 100.0) / window_total
            self.stdout.write(f"  - {row['source']}: {row['total']} ({pct:.1f}%)")
        self.stdout.write('')

    def _print_barber_distribution(self, window_bookings):
        self.stdout.write('Agendamentos por barbeiro na janela:')
        grouped = (
            window_bookings.values('barber__public_name')
            .annotate(total=Count('id'))
            .order_by('-total')
        )

        if not grouped:
            self.stdout.write('  - sem dados')
            self.stdout.write('')
            return

        for row in grouped[:10]:
            self.stdout.write(f"  - {row['barber__public_name']}: {row['total']}")
        self.stdout.write('')

    def _print_daily_throughput(self, window_bookings, days):
        self.stdout.write('Produtividade diária na janela:')
        if days <= 0:
            self.stdout.write('  - sem dados')
            self.stdout.write('')
            return

        total = window_bookings.count()
        avg = total / days
        by_day = (
            window_bookings.values('date')
            .annotate(total=Count('id'))
            .order_by('date')
        )

        ranked = sorted(by_day, key=lambda row: row['total'], reverse=True)
        peak = ranked[0] if ranked else None
        low = ranked[-1] if ranked else None

        self.stdout.write(f'  - média/dia: {avg:.2f}')
        if peak:
            self.stdout.write(f"  - pico: {peak['date']} ({peak['total']})")
        if low:
            self.stdout.write(f"  - menor: {low['date']} ({low['total']})")
        self.stdout.write('  - primeiros dias na janela:')
        for row in by_day[:7]:
            self.stdout.write(f"    {row['date']}: {row['total']}")
        self.stdout.write('')
