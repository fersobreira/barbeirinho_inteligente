"""
Management command para popular o banco com dados iniciais de exemplo.

Uso:
    python manage.py seed_data
    python manage.py seed_data --sample-barbers 20 --customers 500 --days 45 --bookings-per-day 80

Cria:
- Configurações da barbearia
- 4 serviços
- 3 barbeiros com usuários
- Horários de trabalho
- 1 superusuário admin (se não existir)
- Opcionalmente, volume de clientes e agendamentos para testes
"""

import random
from datetime import date, timedelta, time

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Popula o banco com dados iniciais de exemplo'

    def add_arguments(self, parser):
        parser.add_argument(
            '--sample-barbers',
            type=int,
            default=0,
            help='Quantidade de barbeiros adicionais para criar (além dos 3 padrão).'
        )
        parser.add_argument(
            '--customers',
            type=int,
            default=0,
            help='Quantidade de clientes de teste para criar/garantir.'
        )
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Janela de dias usada para distribuir agendamentos de teste.'
        )
        parser.add_argument(
            '--bookings-per-day',
            type=int,
            default=0,
            help='Quantidade alvo de agendamentos por dia na janela.'
        )
        parser.add_argument(
            '--seed',
            type=int,
            default=42,
            help='Semente aleatória para geração determinística de dados.'
        )
        parser.add_argument(
            '--clear-bookings',
            action='store_true',
            help='Remove todos os agendamentos antes de popular volume de teste.'
        )
        parser.add_argument(
            '--clear-customers',
            action='store_true',
            help='Remove todos os clientes antes de popular volume de teste.'
        )

    def handle(self, *args, **options):
        rng = random.Random(options['seed'])

        self.stdout.write(self.style.MIGRATE_HEADING('\n🪒 Populando dados iniciais da Barbearia Prime...\n'))

        self._create_business()
        self._create_services()
        self._create_barbers()
        self._create_sample_barbers(options['sample_barbers'])
        self._create_superuser()

        if options['clear_bookings']:
            self._clear_bookings()
        if options['clear_customers']:
            self._clear_customers()

        if options['customers'] > 0:
            self._create_customers(options['customers'])

        if options['bookings_per_day'] > 0:
            self._create_booking_volume(
                days=options['days'],
                bookings_per_day=options['bookings_per_day'],
                rng=rng,
            )

        self.stdout.write(self.style.SUCCESS('\n✅ Dados criados com sucesso!\n'))
        self.stdout.write('Login admin: admin / admin123\n')
        self.stdout.write('Login João:  joao / barber123\n')
        self.stdout.write('Login Lucas: lucas / barber123\n')
        self.stdout.write('Login Fernando: fernando / barber123\n')

    def _create_business(self):
        from business.models import BusinessSettings
        obj, created = BusinessSettings.objects.get_or_create(pk=1, defaults={
            'name': 'Barbearia Prime',
            'address': 'Rua Exemplo, 123 — Centro, São Paulo/SP',
            'phone': '(11) 3333-4444',
            'whatsapp': '(11) 99999-9999',
            'instagram': '@barbeariaprime',
            'opening_time': time(9, 0),
            'closing_time': time(19, 0),
            'appointment_interval_minutes': 30,
        })
        if created:
            self.stdout.write('  ✓ Configurações da barbearia criadas')
        else:
            self.stdout.write('  · Configurações já existem')

    def _create_services(self):
        from services.models import Service
        services_data = [
            {'name': 'Corte Masculino', 'description': 'Corte clássico ou moderno, na tesoura ou máquina.', 'price': '40.00', 'duration_minutes': 40},
            {'name': 'Barba', 'description': 'Barba modelada com navalha e toalha quente.', 'price': '30.00', 'duration_minutes': 30},
            {'name': 'Corte + Barba', 'description': 'Combo completo com desconto.', 'price': '65.00', 'duration_minutes': 70},
            {'name': 'Sobrancelha', 'description': 'Sobrancelha alinhada e modelada.', 'price': '15.00', 'duration_minutes': 15},
        ]
        count = 0
        for s in services_data:
            obj, created = Service.objects.get_or_create(name=s['name'], defaults=s)
            if created:
                count += 1
        self.stdout.write(f'  ✓ {count} serviços criados ({Service.objects.count()} total)')

    def _create_barbers(self):
        from barbers.models import Barber
        from schedules.models import WorkingHour

        barbers_data = [
            {'username': 'joao', 'public_name': 'João Silva', 'bio': 'Especialista em cortes clássicos e modernos.', 'phone': '(11) 91111-1111'},
            {'username': 'lucas', 'public_name': 'Lucas Oliveira', 'bio': 'Mestre em barba e degradê.', 'phone': '(11) 92222-2222'},
            {'username': 'fernando', 'public_name': 'Fernando Santos', 'bio': 'Expert em estilos descolados e pompadours.', 'phone': '(11) 93333-3333'},
        ]

        for data in barbers_data:
            user, user_created = User.objects.get_or_create(
                username=data['username'],
                defaults={'first_name': data['public_name'].split()[0]}
            )
            if user_created:
                user.set_password('barber123')
                user.save()

            barber, barber_created = Barber.objects.get_or_create(
                user=user,
                defaults={
                    'public_name': data['public_name'],
                    'bio': data['bio'],
                    'phone': data['phone'],
                    'active': True,
                    'can_manage_own_schedule': True,
                }
            )

            if barber_created:
                self.stdout.write(f'  ✓ Barbeiro {barber.public_name} criado')
                # Criar horários de trabalho: segunda a sábado
                for weekday in range(6):  # 0=seg, 5=sab
                    WorkingHour.objects.get_or_create(
                        barber=barber,
                        weekday=weekday,
                        defaults={
                            'start_time': time(9, 0),
                            'end_time': time(19, 0),
                            'break_start': time(12, 0),
                            'break_end': time(13, 0),
                            'active': True,
                        }
                    )
                self.stdout.write(f'    ✓ Horários de trabalho criados (seg-sab 09:00–19:00)')
            else:
                self.stdout.write(f'  · Barbeiro {barber.public_name} já existe')

    def _create_sample_barbers(self, count):
        from barbers.models import Barber
        from schedules.models import WorkingHour

        if count <= 0:
            return

        first_names = [
            'André', 'Bruno', 'Caio', 'Diego', 'Eduardo', 'Felipe', 'Gabriel', 'Henrique',
            'Igor', 'Juliano', 'Kaique', 'Leandro', 'Marcos', 'Nicolas', 'Otávio', 'Paulo',
            'Rafael', 'Samuel', 'Thiago', 'Vinícius',
        ]
        last_names = [
            'Almeida', 'Barros', 'Cardoso', 'Dias', 'Esteves', 'Ferreira', 'Gomes', 'Lopes',
            'Moraes', 'Nogueira', 'Pereira', 'Queiroz', 'Ribeiro', 'Souza', 'Teixeira', 'Vieira',
        ]

        created = 0
        for i in range(1, count + 1):
            username = f'barber_demo_{i:03d}'
            first = first_names[(i - 1) % len(first_names)]
            last = last_names[(i - 1) % len(last_names)]
            public_name = f'{first} {last}'

            user, user_created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'email': f'{username}@barbeariaprime.com',
                },
            )
            if user_created:
                user.set_password('barber123')
                user.save(update_fields=['password'])

            barber, barber_created = Barber.objects.get_or_create(
                user=user,
                defaults={
                    'public_name': public_name,
                    'bio': 'Barbeiro de demonstração para cenários de carga e testes.',
                    'phone': f'(11) 9{i:04d}-{(1000 + i) % 10000:04d}',
                    'active': True,
                    'can_manage_own_schedule': True,
                }
            )

            for weekday in range(6):
                WorkingHour.objects.get_or_create(
                    barber=barber,
                    weekday=weekday,
                    defaults={
                        'start_time': time(9, 0),
                        'end_time': time(19, 0),
                        'break_start': time(12, 0),
                        'break_end': time(13, 0),
                        'active': True,
                    }
                )

            if barber_created:
                created += 1

        self.stdout.write(f'  ✓ {created} barbeiros de demonstração criados ({count} solicitados)')

    def _clear_bookings(self):
        from bookings.models import Booking

        deleted, _ = Booking.objects.all().delete()
        self.stdout.write(f'  ✓ Agendamentos removidos: {deleted}')

    def _clear_customers(self):
        from customers.models import Customer

        deleted, _ = Customer.objects.all().delete()
        self.stdout.write(f'  ✓ Clientes removidos: {deleted}')

    def _create_customers(self, count):
        from customers.models import Customer

        first_names = [
            'Ana', 'Beatriz', 'Carlos', 'Daniel', 'Erika', 'Fabio', 'Giovana', 'Helena',
            'Isabela', 'Joana', 'Karen', 'Leonardo', 'Mariana', 'Natália', 'Patricia', 'Renato',
            'Sérgio', 'Tatiane', 'Valéria', 'Yuri',
        ]
        last_names = [
            'Araujo', 'Batista', 'Campos', 'Duarte', 'Faria', 'Garcia', 'Lima', 'Mendes',
            'Neves', 'Oliveira', 'Pinto', 'Rezende', 'Silva', 'Torres', 'Vieira',
        ]

        created = 0
        for i in range(1, count + 1):
            first = first_names[(i - 1) % len(first_names)]
            last = last_names[((i * 3) - 1) % len(last_names)]
            full_name = f'{first} {last} #{i:03d}'
            phone = f'1198{i:07d}'

            _, was_created = Customer.objects.get_or_create(
                phone=phone,
                defaults={
                    'name': full_name,
                    'email': f'cliente{i:03d}@example.com',
                    'notes': 'Cliente de demonstração para testes.',
                }
            )
            if was_created:
                created += 1

        self.stdout.write(f'  ✓ {created} clientes criados ({count} solicitados)')

    def _create_booking_volume(self, days, bookings_per_day, rng):
        from barbers.models import Barber
        from bookings.models import Booking
        from customers.models import Customer
        from schedules.services import calculate_end_time, get_available_slots
        from services.models import Service

        if days <= 0:
            self.stdout.write('  · Janela de dias inválida; agendamentos de volume ignorados')
            return

        barbers = list(Barber.objects.filter(active=True))
        services = list(Service.objects.filter(active=True))
        customers = list(Customer.objects.all())

        if not barbers or not services or not customers:
            self.stdout.write('  · Faltam barbeiros/serviços/clientes para gerar agendamentos de volume')
            return

        status_by_time = {
            'past': [
                Booking.STATUS_COMPLETED,
                Booking.STATUS_COMPLETED,
                Booking.STATUS_COMPLETED,
                Booking.STATUS_NO_SHOW,
                Booking.STATUS_CANCELLED,
            ],
            'future': [
                Booking.STATUS_PENDING,
                Booking.STATUS_CONFIRMED,
                Booking.STATUS_CONFIRMED,
                Booking.STATUS_CANCELLED,
            ],
        }

        created_count = 0
        today = date.today()
        start_date = today - timedelta(days=max(1, days // 3))

        for day_offset in range(days):
            target_date = start_date + timedelta(days=day_offset)

            for _ in range(bookings_per_day):
                barber = rng.choice(barbers)
                service = rng.choice(services)
                slots = get_available_slots(barber, service, target_date)
                if not slots:
                    continue

                slot = rng.choice(slots)
                start_time = time.fromisoformat(slot)
                end_time = calculate_end_time(start_time, service.duration_minutes)
                customer = rng.choice(customers)

                period = 'past' if target_date < today else 'future'
                status = rng.choice(status_by_time[period])
                source = rng.choice([
                    Booking.SOURCE_WEB,
                    Booking.SOURCE_ADMIN,
                    Booking.SOURCE_BARBER,
                    Booking.SOURCE_AI_CHAT,
                    Booking.SOURCE_WHATSAPP,
                ])

                Booking.objects.create(
                    customer_name=customer.name,
                    customer_phone=customer.phone,
                    customer_email=customer.email,
                    barber=barber,
                    service=service,
                    date=target_date,
                    start_time=start_time,
                    end_time=end_time,
                    status=status,
                    notes='Agendamento gerado automaticamente para testes de volume.',
                    source=source,
                    created_by=None,
                )
                created_count += 1

        self.stdout.write(
            f'  ✓ {created_count} agendamentos de volume criados '
            f'({bookings_per_day}/dia por {days} dias solicitados)'
        )

    def _create_superuser(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@barbeariaprime.com', 'admin123')
            self.stdout.write('  ✓ Superusuário admin criado (senha: admin123)')
        else:
            self.stdout.write('  · Superusuário admin já existe')
