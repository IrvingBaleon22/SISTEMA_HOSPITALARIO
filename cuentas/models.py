from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        ADMIN = "ADMIN", "Administrador"
        MEDICO = "MEDICO", "Médico"
        ENFERMERIA = "ENFERMERIA", "Enfermería"
        RECEPCION = "RECEPCION", "Recepción"
        FARMACIA = "FARMACIA", "Farmacia"
        CAJA = "CAJA", "Caja"

    rol = models.CharField(max_length=12, choices=Rol.choices, default=Rol.RECEPCION)

    def tiene_rol(self, *roles):
        return self.is_superuser or self.rol == self.Rol.ADMIN or self.rol in roles

class Bitacora(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    fecha = models.DateTimeField(auto_now_add=True)
    accion = models.CharField(max_length=20)
    tabla = models.CharField(max_length=60)
    registro_id = models.BigIntegerField()
    detalle = models.TextField(blank=True)

    class Meta:
        ordering = ["-fecha"]
        verbose_name = "registro de bitácora"
        verbose_name_plural = "bitácora"
