from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q

class Paciente(models.Model):
    SEXO = [("F", "Femenino"), ("M", "Masculino"), ("X", "Otro")]
    nombre = models.CharField("nombre(s)", max_length=80)
    apellido_paterno = models.CharField(max_length=60)
    apellido_materno = models.CharField(max_length=60, blank=True)
    curp = models.CharField("CURP", max_length=18, blank=True, validators=[
        RegexValidator(r"^[A-Z]{4}\d{6}[HMX][A-Z]{5}[A-Z0-9]\d$", "CURP con formato inválido.")])
    fecha_nacimiento = models.DateField("fecha de nacimiento")
    sexo = models.CharField(max_length=1, choices=SEXO)
    telefono = models.CharField("teléfono", max_length=20, blank=True)
    domicilio = models.CharField(max_length=200, blank=True)
    alergias = models.TextField(blank=True)
    contacto_emergencia = models.CharField("contacto de emergencia", max_length=120, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["apellido_paterno", "apellido_materno", "nombre"]
        constraints = [models.UniqueConstraint(fields=["curp"], condition=~Q(curp=""), name="curp_unica")]

    @property
    def expediente(self):
        return f"EXP-{self.pk:06d}"

    def __str__(self):
        return f"{self.apellido_paterno} {self.apellido_materno} {self.nombre}".replace("  ", " ")
