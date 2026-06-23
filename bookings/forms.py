from django import forms
from django.core.exceptions import ValidationError
from datetime import date as date_type

from .models import Booking
from barbers.models import Barber
from services.models import Service
from schedules.services import check_slot_available, calculate_end_time


class BookingPublicForm(forms.Form):
    """Formulário público para agendamento de clientes."""

    service = forms.ModelChoiceField(
        queryset=Service.objects.filter(active=True),
        label='Serviço',
        empty_label='Selecione o serviço'
    )
    barber = forms.ModelChoiceField(
        queryset=Barber.objects.filter(active=True),
        label='Barbeiro',
        empty_label='Selecione o barbeiro'
    )
    date = forms.DateField(
        label='Data',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    start_time = forms.TimeField(
        label='Horário',
        widget=forms.TimeInput(attrs={'type': 'time'})
    )
    customer_name = forms.CharField(label='Seu nome', max_length=150)
    customer_phone = forms.CharField(label='WhatsApp', max_length=20)
    customer_email = forms.EmailField(label='E-mail (opcional)', required=False)
    notes = forms.CharField(
        label='Observações', required=False,
        widget=forms.Textarea(attrs={'rows': 2})
    )

    def clean(self):
        cleaned_data = super().clean()
        service = cleaned_data.get('service')
        barber = cleaned_data.get('barber')
        booking_date = cleaned_data.get('date')
        start_time = cleaned_data.get('start_time')

        if not all([service, barber, booking_date, start_time]):
            return cleaned_data

        # Validar que a data não é no passado
        if booking_date < date_type.today():
            raise ValidationError('Não é possível agendar em datas passadas.')

        # Validar disponibilidade do horário (regra de negócio no backend)
        if not check_slot_available(barber, service, booking_date, start_time):
            raise ValidationError(
                'Este horário não está disponível. Por favor, escolha outro.'
            )

        # Calcular horário de fim
        cleaned_data['end_time'] = calculate_end_time(start_time, service.duration_minutes)
        return cleaned_data


class BookingAdminForm(forms.ModelForm):
    """Formulário para criação/edição de agendamentos pelo admin."""

    class Meta:
        model = Booking
        fields = [
            'customer_name', 'customer_phone', 'customer_email',
            'barber', 'service', 'date', 'start_time',
            'status', 'notes', 'source'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'start_time': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        service = cleaned_data.get('service')
        barber = cleaned_data.get('barber')
        booking_date = cleaned_data.get('date')
        start_time = cleaned_data.get('start_time')

        if not all([service, barber, booking_date, start_time]):
            return cleaned_data

        # Calcular horário de fim automaticamente
        cleaned_data['end_time'] = calculate_end_time(start_time, service.duration_minutes)

        # Verificar conflito com outros agendamentos do barbeiro (excluindo o próprio)
        qs = Booking.objects.filter(
            barber=barber,
            date=booking_date,
        ).exclude(status=Booking.STATUS_CANCELLED)

        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        end_time = cleaned_data['end_time']
        conflict = qs.filter(
            start_time__lt=end_time,
            end_time__gt=start_time
        ).exists()

        if conflict:
            raise ValidationError('Já existe um agendamento neste horário para este barbeiro.')

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.end_time = self.cleaned_data['end_time']
        if commit:
            instance.save()
        return instance


class BlockedTimeForm(forms.Form):
    """Formulário para bloqueio de horário."""

    date = forms.DateField(
        label='Data',
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')
    )
    start_time = forms.TimeField(
        label='Início',
        widget=forms.TimeInput(attrs={'type': 'time'}, format='%H:%M')
    )
    end_time = forms.TimeField(
        label='Fim',
        widget=forms.TimeInput(attrs={'type': 'time'}, format='%H:%M')
    )
    reason = forms.CharField(label='Motivo', max_length=255, required=False)
