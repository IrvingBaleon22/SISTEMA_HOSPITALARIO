from datetime import date,datetime,time,timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404,redirect,render
from django.utils import timezone
from django.db.models import Count
from cuentas.utils import registrar,roles
from .forms import CitaForm
from .models import Cita,Medico
from pacientes.models import Paciente
from gestion.models import Consulta,Ingreso,Medicamento

def _del_dia(dia):
 desde=timezone.make_aware(datetime.combine(dia,time.min))
 return Cita.objects.filter(inicio__gte=desde,inicio__lt=desde+timedelta(days=1)).select_related("paciente","medico__usuario")
@login_required
def inicio(request):
 hoy=timezone.localdate();ver=request.user.tiene_rol("RECEPCION","MEDICO","ENFERMERIA")
 citas=_del_dia(hoy) if ver else []
 if ver and request.user.rol=="MEDICO": citas=citas.filter(medico__usuario=request.user)
 return render(request,"inicio.html",{"citas":citas,"ver":ver,"hoy":hoy,"kpis":{"pacientes":Paciente.objects.count(),"citas":Cita.objects.count(),"consultas":Consulta.objects.count(),"internados":Ingreso.objects.filter(estado="INTERNADO").count()},"alertas":Medicamento.objects.filter(existencia__lte=0).count()})
@roles("RECEPCION","MEDICO","ENFERMERIA")
def agenda(request):
 try:dia=date.fromisoformat(request.GET.get("dia",""))
 except ValueError:dia=timezone.localdate()
 citas=_del_dia(dia)
 if request.user.rol=="MEDICO": citas=citas.filter(medico__usuario=request.user)
 return render(request,"citas/agenda.html",{"citas":citas,"dia":dia})
@roles("RECEPCION")
def editar(request,pk=None):
 cita=get_object_or_404(Cita,pk=pk) if pk else None
 form=CitaForm(request.POST or None,instance=cita)
 if request.method=="POST" and form.is_valid():
  with transaction.atomic():
   obj=form.save();registrar(request.user,"editar" if pk else "crear",obj,form.changed_data)
  messages.success(request,"Cita guardada correctamente.");return redirect(f"/citas/?dia={timezone.localtime(obj.inicio).date()}")
 return render(request,"form.html",{"form":form,"titulo":"Editar cita" if pk else "Nueva cita","icono":"calendar-plus","sin_medicos":not Medico.objects.filter(usuario__is_active=True).exists()})
