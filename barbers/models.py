from django.db import models
from django.contrib.auth.models import User


class Barber(models.Model):
    """Perfil de barbeiro vinculado a um usuário Django."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='barber_profile',
        verbose_name='Usuário'
    )
    public_name = models.CharField('Nome público', max_length=100)
    bio = models.TextField('Biografia', blank=True)
    photo = models.ImageField('Foto', upload_to='barbers/', blank=True, null=True)
    phone = models.CharField('Telefone', max_length=20, blank=True)
    active = models.BooleanField('Ativo', default=True)
    can_manage_own_schedule = models.BooleanField(
        'Pode gerenciar própria agenda', default=True
    )
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'Barbeiro'
        verbose_name_plural = 'Barbeiros'
        ordering = ['public_name']

    def __str__(self):
        return self.public_name
