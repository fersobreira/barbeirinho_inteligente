from django.db import models


class ChatSession(models.Model):
    """Sessão de conversa com a IA."""

    STATUS_ACTIVE = 'active'
    STATUS_CLOSED = 'closed'

    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Ativa'),
        (STATUS_CLOSED, 'Encerrada'),
    ]

    customer_name = models.CharField('Nome do cliente', max_length=150, blank=True)
    customer_phone = models.CharField('Telefone/WhatsApp', max_length=20, blank=True)
    status = models.CharField(
        'Status', max_length=20,
        choices=STATUS_CHOICES, default=STATUS_ACTIVE
    )
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Sessão de Chat'
        verbose_name_plural = 'Sessões de Chat'
        ordering = ['-created_at']

    def __str__(self):
        return f'Sessão {self.pk} - {self.customer_name or "Anônimo"}'


class ChatMessage(models.Model):
    """Mensagem de uma sessão de chat."""

    ROLE_USER = 'user'
    ROLE_ASSISTANT = 'assistant'
    ROLE_SYSTEM = 'system'
    ROLE_TOOL = 'tool'

    ROLE_CHOICES = [
        (ROLE_USER, 'Usuário'),
        (ROLE_ASSISTANT, 'Assistente'),
        (ROLE_SYSTEM, 'Sistema'),
        (ROLE_TOOL, 'Ferramenta'),
    ]

    session = models.ForeignKey(
        ChatSession, on_delete=models.CASCADE,
        related_name='messages', verbose_name='Sessão'
    )
    role = models.CharField('Papel', max_length=20, choices=ROLE_CHOICES)
    content = models.TextField('Conteúdo')
    intent = models.CharField('Intenção detectada', max_length=100, blank=True)
    metadata = models.JSONField('Metadados', default=dict, blank=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)

    class Meta:
        verbose_name = 'Mensagem de Chat'
        verbose_name_plural = 'Mensagens de Chat'
        ordering = ['created_at']

    def __str__(self):
        return f'[{self.role}] Sessão {self.session_id}: {self.content[:50]}'
