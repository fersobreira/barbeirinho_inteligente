from django import forms
from .models import Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'birthday', 'notes']
        widgets = {
            'birthday': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Preferências, alergias, observações...'}),
            'phone': forms.TextInput(attrs={'placeholder': '(11) 99999-9999'}),
        }
        labels = {
            'name': 'Nome completo *',
            'phone': 'WhatsApp *',
        }
