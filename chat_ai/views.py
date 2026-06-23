"""
Views do Chat IA.
Estrutura preparada para integração futura com LLM (OpenAI, Ollama, etc.).
No momento, usa respostas simuladas baseadas em palavras-chave.
"""

import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import ChatSession, ChatMessage
from .tools import (
    list_services, list_barbers,
    check_available_slots, get_business_info, simulate_ai_response
)


def chat_home(request):
    """Página principal do chat IA."""
    # Cria ou recupera sessão da sessão HTTP
    session_id = request.session.get('chat_session_id')

    if session_id:
        try:
            chat_session = ChatSession.objects.get(pk=session_id, status=ChatSession.STATUS_ACTIVE)
        except ChatSession.DoesNotExist:
            chat_session = None
    else:
        chat_session = None

    if not chat_session:
        chat_session = ChatSession.objects.create()
        request.session['chat_session_id'] = chat_session.pk

        # Mensagem de boas-vindas do assistente
        ChatMessage.objects.create(
            session=chat_session,
            role=ChatMessage.ROLE_ASSISTANT,
            content=(
                'Olá! 👋 Bem-vindo à Barbearia Prime! '
                'Sou seu assistente virtual. Posso te ajudar a agendar um horário, '
                'ver nossos serviços e muito mais. Como posso te ajudar hoje?'
            )
        )

    messages_qs = chat_session.messages.order_by('created_at')

    return render(request, 'chat_ai/chat.html', {
        'chat_session': chat_session,
        'chat_messages': messages_qs,
    })


@require_POST
def send_message(request):
    """Recebe mensagem do usuário e retorna resposta da IA."""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'error': 'Dados inválidos.'}, status=400)

    if not user_message:
        return JsonResponse({'error': 'Mensagem vazia.'}, status=400)

    chat_session = get_object_or_404(ChatSession, pk=session_id)

    # Salva mensagem do usuário
    ChatMessage.objects.create(
        session=chat_session,
        role=ChatMessage.ROLE_USER,
        content=user_message,
    )

    # Gera resposta simulada (substituir por LLM real futuramente)
    history = list(chat_session.messages.order_by('created_at').values('role', 'content'))
    response_text, intent = simulate_ai_response(user_message, history, chat_session)

    # Salva resposta do assistente
    ChatMessage.objects.create(
        session=chat_session,
        role=ChatMessage.ROLE_ASSISTANT,
        content=response_text,
        intent=intent,
    )

    # Atualiza nome/telefone do cliente na sessão se identificados
    chat_session.refresh_from_db()

    return JsonResponse({
        'response': response_text,
        'intent': intent,
    })
