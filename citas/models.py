from datetime import timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class Medico(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                   limit_choices_to={"rol": "MEDICO"})
    cedula = models.CharField("cédula profesional", max_length=15, unique=True)
    especialidad = models.CharField(max_length=80)
    consultorio = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = "médico"

    def __str__(self):
        return f"Dr(a). {self.usuario.get_full_name() or self.usuario.username} ({self.especialidad})"

class Cita(models.Model):
    DURACION = timedelta(minutes=30)

    class Estado(models.TextChoices):
        PROGRAMADA = "PROGRAMADA", "Programada"
        ATENDIDA = "ATENDIDA", "Atendida"
        CANCELADA = "CANCELADA", "Cancelada"
        NO_ASISTIO = "NO_ASISTIO", "No asistió"

    paciente = models.ForeignKey("pacientes.Paciente", on_delete=models.PROTECT)
    medico = models.ForeignKey(Medico, on_delete=models.PROTECT, verbose_name="médico")
    inicio = models.DateTimeField("fecha y hora")
    motivo = models.CharField(max_length=200)
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.PROGRAMADA)

    class Meta:
        ordering = ["inicio"]

    def clean(self):
        if not (self.inicio and self.medico_id and self.paciente_id) or self.estado == self.Estado.CANCELADA:
            return
        cercanas = Cita.objects.exclude(pk=self.pk).exclude(estado=self.Estado.CANCELADA).filter(
            inicio__gt=self.inicio - self.DURACION, inicio__lt=self.inicio + self.DURACION)
        if cercanas.filter(medico_id=self.medico_id).exists():
            raise ValidationError("El médico ya tiene una cita en ese horario.")
        if cercanas.filter(paciente_id=self.paciente_id).exists():
            raise ValidationError("El paciente ya tiene una cita en ese horario.")
