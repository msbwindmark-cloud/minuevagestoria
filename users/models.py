from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    email = models.EmailField(_('email address'), unique=True)
    telefono = models.CharField('Teléfono', max_length=20, blank=True, null=True)
    is_gestor = models.BooleanField('Es gestor', default=False)
    is_notario = models.BooleanField('Es notario', default=False)
    is_oficial = models.BooleanField('Es oficial de notaría', default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f'{self.get_full_name() or self.email}'

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
