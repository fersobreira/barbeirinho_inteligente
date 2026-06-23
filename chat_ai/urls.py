from django.urls import path
from . import views

app_name = 'chat_ai'

urlpatterns = [
    path('chat/', views.chat_home, name='home'),
    path('chat/enviar/', views.send_message, name='send_message'),
]
