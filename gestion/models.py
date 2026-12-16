from django.conf import settings
from django.db import models
from django.utils import timezone
class Consulta(models.Model):
    paciente=models.ForeignKey("pacientes.Paciente",on_delete=models.PROTECT,related_name="consultas")
    medico=models.ForeignKey("citas.Medico",on_delete=models.PROTECT,related_name="consultas")
    cita=models.OneToOneField("citas.Cita",on_delete=models.SET_NULL,null=True,blank=True,related_name="consulta")
    fecha=models.DateTimeField(default=timezone.now)
    motivo=models.TextField(); sintomas=models.TextField(blank=True); diagnostico=models.TextField(); tratamiento=models.TextField(blank=True); notas=models.TextField(blank=True)
    creado_por=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    class Meta: ordering=["-fecha"]; verbose_name="consulta clínica"; verbose_name_plural="consultas clínicas"
    def __str__(self): return f"{self.paciente} - {self.fecha:%d/%m/%Y}"
class Medicamento(models.Model):
    nombre=models.CharField(max_length=120); presentacion=models.CharField(max_length=100,blank=True); concentracion=models.CharField(max_length=80,blank=True)
    existencia=models.PositiveIntegerField(default=0); existencia_minima=models.PositiveIntegerField(default=5); activo=models.BooleanField(default=True)
    class Meta: ordering=["nombre"]
    def __str__(self): return f"{self.nombre} {self.concentracion}".strip()
class Receta(models.Model):
    consulta=models.ForeignKey(Consulta,on_delete=models.PROTECT,related_name="recetas"); medicamento=models.ForeignKey(Medicamento,on_delete=models.PROTECT)
    dosis=models.CharField(max_length=120); frecuencia=models.CharField(max_length=120); duracion=models.CharField(max_length=80); indicaciones=models.TextField(blank=True); cantidad=models.PositiveIntegerField(default=1)
    class Meta: verbose_name="receta"; verbose_name_plural="recetas"
class Ingreso(models.Model):
    class Estado(models.TextChoices):
        INTERNADO="INTERNADO","Internado"; ALTA="ALTA","Alta"; TRASLADO="TRASLADO","Traslado"
    paciente=models.ForeignKey("pacientes.Paciente",on_delete=models.PROTECT); medico=models.ForeignKey("citas.Medico",on_delete=models.PROTECT)
    habitacion=models.CharField(max_length=30); cama=models.CharField(max_length=20,blank=True); fecha_ingreso=models.DateTimeField(default=timezone.now); fecha_alta=models.DateTimeField(null=True,blank=True)
    motivo=models.TextField(); estado=models.CharField(max_length=12,choices=Estado.choices,default=Estado.INTERNADO); observaciones=models.TextField(blank=True)
    class Meta: ordering=["-fecha_ingreso"]
    def __str__(self): return f"{self.paciente} · {self.habitacion}/{self.cama}"
