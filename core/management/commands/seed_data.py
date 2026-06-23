"""
Management command para popular o banco com dados iniciais de exemplo.

Uso:
    python manage.py seed_data

Cria:
- Configurações da barbearia
- 4 serviços
- 3 barbeiros com usuários
- Horários de trabalho
- 1 superusuário admin (se não existir)
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import time


class Command(BaseCommand):
    help = 'Popula o banco com dados iniciais de exemplo'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🪒 Populando dados iniciais da Barbearia Prime...\n'))

        self._create_business()
        self._create_services()
        self._create_barbers()
        self._create_superuser()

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

    def _create_superuser(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@barbeariaprime.com', 'admin123')
            self.stdout.write('  ✓ Superusuário admin criado (senha: admin123)')
        else:
            self.stdout.write('  · Superusuário admin já existe')
