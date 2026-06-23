from django.urls import path
from . import views

app_name = 'customers'

urlpatterns = [
    path('painel/admin/clientes/', views.customer_list, name='list'),
    path('painel/admin/clientes/novo/', views.customer_create, name='create'),
    path('painel/admin/clientes/<int:pk>/', views.customer_detail, name='detail'),
    path('painel/admin/clientes/<int:pk>/editar/', views.customer_edit, name='edit'),
]
