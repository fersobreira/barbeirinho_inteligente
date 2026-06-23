from business.models import BusinessSettings


def business_settings(request):
    """Injeta configurações da barbearia em todos os templates."""
    try:
        settings = BusinessSettings.get_settings()
    except Exception:
        settings = None
    return {'business': settings}
