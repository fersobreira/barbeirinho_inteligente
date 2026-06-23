from django import forms
from .models import BusinessSettings


class BusinessSettingsForm(forms.ModelForm):
    class Meta:
        model = BusinessSettings
        fields = [
            'name', 'logo', 'address', 'phone', 'whatsapp',
            'instagram', 'opening_time', 'closing_time',
            'appointment_interval_minutes', 'default_timezone'
        ]
        widgets = {
            'opening_time': forms.TimeInput(attrs={'type': 'time'}),
            'closing_time': forms.TimeInput(attrs={'type': 'time'}),
        }
