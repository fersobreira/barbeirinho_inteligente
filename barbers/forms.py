from django import forms
from .models import Barber


class BarberForm(forms.ModelForm):
    class Meta:
        model = Barber
        fields = ['public_name', 'bio', 'photo', 'phone', 'active', 'can_manage_own_schedule']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }


class BarberStatusForm(forms.Form):
    """Formulário simples para ativar/desativar barbeiro."""
    active = forms.BooleanField(required=False)
