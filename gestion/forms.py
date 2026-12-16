from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Consulta,Medicamento,Ingreso
from citas.models import Medico
from cuentas.models import Usuario
class UIForm(forms.ModelForm):
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw)
  for f in self.fields.values(): f.widget.attrs.setdefault("class","form-control")
class ConsultaForm(UIForm):
 class Meta:
  model=Consulta; fields=["paciente","medico","cita","fecha","motivo","sintomas","diagnostico","tratamiento","notas"]
  widgets={"fecha":forms.DateTimeInput(attrs={"type":"datetime-local"},format="%Y-%m-%dT%H:%M"),"motivo":forms.Textarea(attrs={"rows":2}),"sintomas":forms.Textarea(attrs={"rows":3}),"diagnostico":forms.Textarea(attrs={"rows":3}),"tratamiento":forms.Textarea(attrs={"rows":3}),"notas":forms.Textarea(attrs={"rows":2})}
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw); self.fields["medico"].queryset=Medico.objects.select_related("usuario").filter(usuario__is_active=True); self.fields["cita"].required=False; self.fields["fecha"].input_formats=["%Y-%m-%dT%H:%M","%Y-%m-%d %H:%M"]
 def clean(self):
  cleaned=super().clean(); cita=cleaned.get("cita")
  if cita and (cita.paciente_id!=getattr(cleaned.get("paciente"),"pk",None) or cita.medico_id!=getattr(cleaned.get("medico"),"pk",None)):
   self.add_error("cita","La cita debe corresponder al paciente y al médico seleccionados.")
  return cleaned
class MedicamentoForm(UIForm):
 class Meta: model=Medicamento; fields=["nombre","presentacion","concentracion","existencia","existencia_minima","activo"]
class IngresoForm(UIForm):
 class Meta:
  model=Ingreso; fields=["paciente","medico","habitacion","cama","fecha_ingreso","motivo","estado","fecha_alta","observaciones"]
  widgets={"fecha_ingreso":forms.DateTimeInput(attrs={"type":"datetime-local"},format="%Y-%m-%dT%H:%M"),"fecha_alta":forms.DateTimeInput(attrs={"type":"datetime-local"},format="%Y-%m-%dT%H:%M"),"motivo":forms.Textarea(attrs={"rows":3}),"observaciones":forms.Textarea(attrs={"rows":2})}
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw); self.fields["medico"].queryset=Medico.objects.select_related("usuario").filter(usuario__is_active=True); self.fields["fecha_ingreso"].input_formats=["%Y-%m-%dT%H:%M","%Y-%m-%d %H:%M"]; self.fields["fecha_alta"].input_formats=["%Y-%m-%dT%H:%M","%Y-%m-%d %H:%M"]

class MedicoForm(UIForm):
 class Meta:
  model=Medico; fields=["usuario","cedula","especialidad","consultorio"]
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw)
  self.fields["usuario"].queryset=Usuario.objects.filter(rol="MEDICO",is_active=True,medico__isnull=True).order_by("first_name","last_name")
  self.fields["usuario"].label="Cuenta de usuario médico"
  self.fields["usuario"].empty_label="Selecciona un médico"

class UsuarioForm(UserCreationForm):
 class Meta:
  model=Usuario; fields=["username","first_name","last_name","email","rol"]
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw)
  self.fields["first_name"].label="Nombre(s)"
  self.fields["last_name"].label="Apellidos"
  for f in self.fields.values(): f.widget.attrs.setdefault("class","form-control")
