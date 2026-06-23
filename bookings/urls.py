from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('agendar/', views.booking_wizard, name='wizard'),
    path('agendamento/confirmado/<int:pk>/', views.booking_confirmed, name='confirmed'),
    path('api/horarios-disponiveis/', views.available_slots_api, name='available_slots'),
]
