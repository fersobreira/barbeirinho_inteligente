"""
Ferramentas internas do chat IA.

Estas funções são usadas pelo assistente para consultar dados reais do sistema.
Futuramente serão expostas como "tools" para uma LLM real.
"""

from datetime import date as date_type, datetime
from barbers.models import Barber
from services.models import Service
from business.models import BusinessSettings
from schedules.services import get_available_slots
from bookings.models import Booking


def get_business_info() -> dict:
    """Retorna informações da barbearia."""
    b = BusinessSettings.get_settings()
    return {
        'name': b.name,
        'address': b.address,
        'phone': b.phone,
        'whatsapp': b.whatsapp,
        'instagram': b.instagram,
        'opening_time': str(b.opening_time),
        'closing_time': str(b.closing_time),
    }


def list_services() -> list:
    """Lista todos os serviços ativos."""
    services = Service.objects.filter(active=True)
    return [
        {
            'id': s.id,
            'name': s.name,
            'price': str(s.price),
            'duration_minutes': s.duration_minutes,
            'description': s.description,
        }
        for s in services
    ]


def list_barbers() -> list:
    """Lista todos os barbeiros ativos."""
    barbers = Barber.objects.filter(active=True)
    return [
        {
            'id': b.id,
            'name': b.public_name,
            'bio': b.bio,
        }
        for b in barbers
    ]


def check_available_slots(service_id: int, barber_id: int, date_str: str) -> list:
    """
    Consulta horários disponíveis para serviço/barbeiro/data.
    date_str: formato 'YYYY-MM-DD'
    """
    try:
        barber = Barber.objects.get(pk=barber_id, active=True)
        service = Service.objects.get(pk=service_id, active=True)
        target_date = date_type.fromisoformat(date_str)
        return get_available_slots(barber, service, target_date)
    except Exception:
        return []


def create_booking_from_chat(
    customer_name: str,
    customer_phone: str,
    service_id: int,
    barber_id: int,
    date_str: str,
    start_time_str: str,
    session_id: int,
) -> dict:
    """
    Cria um agendamento a partir do chat IA.
    Sempre valida disponibilidade antes de salvar.
    """
    from schedules.services import check_slot_available, calculate_end_time
    from datetime import time

    try:
        barber = Barber.objects.get(pk=barber_id, active=True)
        service = Service.objects.get(pk=service_id, active=True)
        target_date = date_type.fromisoformat(date_str)
        h, m = map(int, start_time_str.split(':'))
        start_time = time(h, m)

        if not check_slot_available(barber, service, target_date, start_time):
            return {'success': False, 'error': 'Horário não disponível.'}

        end_time = calculate_end_time(start_time, service.duration_minutes)

        booking = Booking.objects.create(
            customer_name=customer_name,
            customer_phone=customer_phone,
            barber=barber,
            service=service,
            date=target_date,
            start_time=start_time,
            end_time=end_time,
            status=Booking.STATUS_PENDING,
            source=Booking.SOURCE_AI_CHAT,
        )

        return {
            'success': True,
            'booking_id': booking.pk,
            'summary': (
                f'{service.name} com {barber.public_name} '
                f'em {target_date.strftime("%d/%m/%Y")} às {start_time_str}'
            ),
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def cancel_booking_from_chat(booking_id: int, customer_phone: str) -> dict:
    """Cancela agendamento via chat, verificando o telefone do cliente."""
    try:
        booking = Booking.objects.get(pk=booking_id, customer_phone=customer_phone)
        if booking.status == Booking.STATUS_CANCELLED:
            return {'success': False, 'error': 'Agendamento já cancelado.'}
        booking.status = Booking.STATUS_CANCELLED
        booking.save()
        return {'success': True}
    except Booking.DoesNotExist:
        return {'success': False, 'error': 'Agendamento não encontrado.'}


# ── Respostas simuladas (substituir por LLM real futuramente) ──────────────────

def simulate_ai_response(user_message: str, history: list, session) -> tuple:
    """
    Gera resposta simulada baseada em palavras-chave.
    Retorna (texto_resposta, intent).

    Para integrar uma LLM real:
    1. Substitua esta função por uma chamada à API (OpenAI, Ollama, etc.)
    2. Passe `history` como contexto da conversa
    3. Passe as funções deste módulo como "tools" da LLM
    """
    msg = user_message.lower()
    intent = 'general'

    # Intenção: listar serviços
    if any(w in msg for w in ['serviço', 'serviços', 'corte', 'barba', 'preço', 'valor', 'quanto']):
        intent = 'list_services'
        services = list_services()
        if services:
            lines = [f'• {s["name"]} — R$ {s["price"]} ({s["duration_minutes"]} min)' for s in services]
            return (
                'Aqui estão nossos serviços:\n\n' + '\n'.join(lines) +
                '\n\nQuer agendar algum? É só me dizer o serviço e a data preferida! 😊',
                intent
            )

    # Intenção: listar barbeiros
    if any(w in msg for w in ['barbeiro', 'barbeiros', 'profissional', 'quem']):
        intent = 'list_barbers'
        barbers = list_barbers()
        if barbers:
            names = ', '.join(b['name'] for b in barbers)
            return (
                f'Nossos barbeiros disponíveis são: {names}. '
                'Com qual deles você prefere agendar?',
                intent
            )

    # Intenção: agendar
    if any(w in msg for w in ['agendar', 'agendamento', 'marcar', 'horário', 'reservar', 'quero']):
        intent = 'schedule'
        return (
            'Claro! Posso te ajudar a agendar. 😊\n\n'
            'Para encontrar o melhor horário, me diga:\n'
            '1. Qual serviço você quer? (ex: corte, barba)\n'
            '2. Você tem preferência de barbeiro?\n'
            '3. Qual data você prefere?\n\n'
            'Ou, se preferir, acesse diretamente nossa página de agendamento! 👇',
            intent
        )

    # Intenção: endereço / localização
    if any(w in msg for w in ['endereço', 'onde', 'localização', 'fica', 'local']):
        intent = 'location'
        info = get_business_info()
        address = info.get('address', 'Endereço não configurado.')
        whatsapp = info.get('whatsapp', '')
        response = f'Estamos localizados em: {address}'
        if whatsapp:
            response += f'\n\nDúvidas? Fale conosco pelo WhatsApp: {whatsapp}'
        return response, intent

    # Intenção: horário de funcionamento
    if any(w in msg for w in ['horário', 'funciona', 'abre', 'fecha', 'funcionamento']):
        intent = 'hours'
        info = get_business_info()
        return (
            f'Funcionamos de {info["opening_time"][:5]} às {info["closing_time"][:5]}. '
            'De segunda a sábado. 📅\n\n'
            'Quer agendar um horário?',
            intent
        )

    # Saudações
    if any(w in msg for w in ['oi', 'olá', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'hey', 'hi']):
        intent = 'greeting'
        info = get_business_info()
        return (
            f'Olá! Bem-vindo à {info["name"]}! 💈\n\n'
            'Posso te ajudar com:\n'
            '• Ver nossos serviços e preços\n'
            '• Agendar um horário\n'
            '• Informações sobre endereço e funcionamento\n\n'
            'Como posso te ajudar?',
            intent
        )

    # Resposta padrão
    return (
        'Entendi! Posso te ajudar com agendamentos, informações sobre serviços e preços. '
        'O que você gostaria de saber? 😊\n\n'
        'Ou, se preferir, você pode agendar diretamente pelo link de agendamento.',
        'general'
    )
