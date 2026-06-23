from django.urls import path
from . import views
from bookings import views as booking_views

app_name = 'dashboard'

urlpatterns = [
    # Redirecionamento inteligente conforme tipo de usuário
    path('painel/', views.redirect_to_panel, name='redirect'),

    # Painel do Barbeiro
    path('painel/barbeiro/', views.barber_panel, name='barber'),
    path('painel/barbeiro/agenda/', views.barber_schedule, name='barber_schedule'),
    path('painel/barbeiro/bloqueios/', views.barber_blocked_times, name='barber_blocked_times'),
    path('painel/barbeiro/bloqueios/<int:pk>/remover/', views.barber_remove_block, name='barber_remove_block'),
    path('painel/barbeiro/agendamento/<int:pk>/status/<str:new_status>/',
         booking_views.barber_update_booking_status, name='barber_update_status'),

    # Painel Admin
    path('painel/admin/', views.admin_home, name='admin_home'),
    path('painel/admin/barbeiros/', views.admin_barbers_list, name='admin_barbers'),
    path('painel/admin/barbeiros/novo/', views.admin_barber_create, name='admin_barber_create'),
    path('painel/admin/barbeiros/<int:pk>/editar/', views.admin_barber_edit, name='admin_barber_edit'),
    path('painel/admin/barbeiros/<int:pk>/toggle/', views.admin_barber_toggle, name='admin_barber_toggle'),
    path('painel/admin/servicos/', views.admin_services_list, name='admin_services'),
    path('painel/admin/servicos/novo/', views.admin_service_create, name='admin_service_create'),
    path('painel/admin/servicos/<int:pk>/editar/', views.admin_service_edit, name='admin_service_edit'),
    path('painel/admin/servicos/<int:pk>/toggle/', views.admin_service_toggle, name='admin_service_toggle'),
    path('painel/admin/agendamentos/', booking_views.admin_bookings_list, name='admin_bookings'),
    path('painel/admin/agendamentos/novo/', booking_views.admin_booking_create, name='admin_booking_create'),
    path('painel/admin/agendamentos/<int:pk>/editar/', booking_views.admin_booking_edit, name='admin_booking_edit'),
    path('painel/admin/agendamentos/<int:pk>/status/<str:new_status>/', booking_views.admin_booking_quick_status, name='admin_booking_quick_status'),
    path('painel/admin/agendamentos/<int:pk>/cancelar/', booking_views.admin_booking_cancel, name='admin_booking_cancel'),
    path('painel/admin/configuracoes/', views.admin_settings, name='admin_settings'),
]
