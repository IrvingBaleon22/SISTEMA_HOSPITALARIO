from django import forms
from django.utils import timezone
from .models import Cita,Medico
class CitaForm(forms.ModelForm):
 class Meta:
  model=Cita;fields=["paciente","medico","inicio","motivo","estado"]
  widgets={"inicio":forms.DateTimeInput(attrs={"type":"datetime-local","class":"form-control"},format="%Y-%m-%dT%H:%M")}
 def __init__(self,*a,**kw):
  super().__init__(*a,**kw)
  self.fields["medico"].queryset=Medico.objects.select_related("usuario").filter(usuario__is_active=True)
  self.fields["inicio"].input_formats=["%Y-%m-%dT%H:%M","%Y-%m-%d %H:%M"]
  for f in self.fields.values():f.widget.attrs.setdefault("class","form-control")
 def clean_inicio(self):
  f=self.cleaned_data["inicio"]
  if "inicio" in self.changed_data and f<timezone.now():raise forms.ValidationError("No se puede agendar en el pasado.")
  return f
