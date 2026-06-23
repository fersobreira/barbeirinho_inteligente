from django.shortcuts import render
from barbers.models import Barber
from services.models import Service
from business.models import BusinessSettings


def home(request):
    """Página inicial pública da barbearia."""
    barbers = Barber.objects.filter(active=True)
    services = Service.objects.filter(active=True)
    business = BusinessSettings.get_settings()

    return render(request, 'core/home.html', {
        'barbers': barbers,
        'services': services,
        'business': business,
    })
