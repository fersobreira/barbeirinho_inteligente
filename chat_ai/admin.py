from django.contrib import admin
from .models import ChatSession, ChatMessage


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ['role', 'content', 'intent', 'metadata', 'created_at']


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'customer_phone', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['customer_name', 'customer_phone']
    inlines = [ChatMessageInline]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session', 'role', 'content_preview', 'intent', 'created_at']
    list_filter = ['role', 'session']
    search_fields = ['content', 'intent']

    def content_preview(self, obj):
        return obj.content[:80]
    content_preview.short_description = 'Conteúdo'
