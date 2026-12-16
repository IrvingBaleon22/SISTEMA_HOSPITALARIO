from django.contrib import messages
from django.db.models import Q,F
from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from cuentas.utils import roles,registrar
from cuentas.models import Usuario,Bitacora
from pacientes.models import Paciente
from citas.models import Medico,Cita
from .models import Consulta,Medicamento,Ingreso
from .forms import ConsultaForm,MedicamentoForm,IngresoForm,MedicoForm,UsuarioForm
@roles("MEDICO","RECEPCION","ENFERMERIA")
def consultas(request):
 qs=Consulta.objects.select_related("paciente","medico__usuario"); q=request.GET.get("q","").strip()
 if request.user.rol=="MEDICO": qs=qs.filter(medico__usuario=request.user)
 if q: qs=qs.filter(Q(paciente__nombre__icontains=q)|Q(paciente__apellido_paterno__icontains=q)|Q(diagnostico__icontains=q))
 return render(request,"gestion/consultas.html",{"items":qs[:200],"q":q})
@roles("MEDICO")
def consulta_nueva(request):
 form=ConsultaForm(request.POST or None)
 if request.method=="POST" and form.is_valid():
  obj=form.save(commit=False);obj.creado_por=request.user
  if hasattr(request.user,"medico"): obj.medico=request.user.medico
  obj.save();registrar(request.user,"crear",obj,form.changed_data);messages.success(request,"Consulta clínica guardada.");return redirect("consultas")
 if request.user.rol=="MEDICO":
  form.fields["medico"].queryset=Medico.objects.filter(usuario=request.user)
  if hasattr(request.user,"medico"):
   medico=request.user.medico
   form.initial["medico"]=medico.pk
   form.fields["paciente"].queryset=Paciente.objects.filter(Q(cita__medico=medico)|Q(consultas__medico=medico)|Q(ingreso__medico=medico)).distinct()
   form.fields["cita"].queryset=Cita.objects.filter(medico=medico).select_related("paciente")
 return render(request,"form.html",{"form":form,"titulo":"Nueva consulta clínica","icono":"clipboard2-pulse"})
@roles("FARMACIA","ADMIN")
def farmacia(request):
 items=Medicamento.objects.all();q=request.GET.get("q","").strip()
 if q:items=items.filter(Q(nombre__icontains=q)|Q(concentracion__icontains=q))
 return render(request,"gestion/farmacia.html",{"items":items,"q":q})
@roles("FARMACIA","ADMIN")
def medicamento_nuevo(request):
 form=MedicamentoForm(request.POST or None)
 if request.method=="POST" and form.is_valid():
  obj=form.save();registrar(request.user,"crear",obj,form.changed_data);messages.success(request,"Medicamento guardado.");return redirect("farmacia")
 return render(request,"form.html",{"form":form,"titulo":"Registrar medicamento","icono":"capsule"})
@roles("ENFERMERIA","RECEPCION","MEDICO")
def ingresos(request):
 qs=Ingreso.objects.select_related("paciente","medico__usuario")
 if request.user.rol=="MEDICO": qs=qs.filter(medico__usuario=request.user)
 return render(request,"gestion/ingresos.html",{"items":qs[:200]})
@roles("ENFERMERIA","RECEPCION","ADMIN")
def ingreso_nuevo(request):
 form=IngresoForm(request.POST or None)
 if request.method=="POST" and form.is_valid():
  obj=form.save();registrar(request.user,"crear",obj,form.changed_data);messages.success(request,"Ingreso hospitalario registrado.");return redirect("ingresos")
 return render(request,"form.html",{"form":form,"titulo":"Nuevo ingreso hospitalario","icono":"hospital"})
@roles("ADMIN")
def medicos(request):return render(request,"gestion/medicos.html",{"items":Medico.objects.select_related("usuario").all()})
@roles("ADMIN")
def medico_nuevo(request):
 form=MedicoForm(request.POST or None)
 if request.method=="POST" and form.is_valid():
  obj=form.save();registrar(request.user,"crear",obj,form.changed_data);messages.success(request,"Perfil médico registrado.");return redirect("medicos")
 return render(request,"form.html",{"form":form,"titulo":"Registrar médico","icono":"person-badge"})
@roles("ADMIN")
def usuarios(request):return render(request,"gestion/usuarios.html",{"items":Usuario.objects.all().order_by("first_name","last_name")})
@roles("ADMIN")
def usuario_nuevo(request):
 form=UsuarioForm(request.POST or None)
 if request.method=="POST" and form.is_valid():
  obj=form.save();registrar(request.user,"crear",obj,form.changed_data);messages.success(request,"Cuenta de usuario creada.");return redirect("usuarios")
 return render(request,"form.html",{"form":form,"titulo":"Crear usuario","icono":"person-plus-fill"})
@roles("ADMIN")
def bitacora(request):return render(request,"gestion/bitacora.html",{"items":Bitacora.objects.select_related("usuario")[:250]})
@login_required
def reporte(request):
 return render(request,"gestion/reportes.html",{"pacientes":Paciente.objects.count(),"citas":Cita.objects.count(),"consultas":Consulta.objects.count(),"ingresos":Ingreso.objects.filter(estado="INTERNADO").count(),"medicamentos":Medicamento.objects.count(),"alertas":Medicamento.objects.filter(activo=True,existencia__lte=F("existencia_minima")).count()})
