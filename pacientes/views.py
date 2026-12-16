from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from cuentas.utils import registrar, roles
from .forms import PacienteForm
from .models import Paciente

@roles("RECEPCION", "MEDICO", "ENFERMERIA")
def lista(request):
    q = request.GET.get("q", "").strip()
    qs = Paciente.objects.all()
    if request.user.rol == "MEDICO":
        qs = qs.filter(Q(cita__medico__usuario=request.user) | Q(consultas__medico__usuario=request.user)
                       | Q(ingreso__medico__usuario=request.user)).distinct()
    for palabra in q.split():
        qs = qs.filter(Q(nombre__icontains=palabra) | Q(apellido_paterno__icontains=palabra)
                       | Q(apellido_materno__icontains=palabra) | Q(curp__icontains=palabra))
    pagina = Paginator(qs, 25).get_page(request.GET.get("page"))
    return render(request, "pacientes/lista.html", {"pagina": pagina, "q": q})

@roles("RECEPCION")
def editar(request, pk=None):
    paciente = get_object_or_404(Paciente, pk=pk) if pk else None
    form = PacienteForm(request.POST or None, instance=paciente)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            obj = form.save()
            registrar(request.user, "editar" if pk else "crear", obj, form.changed_data)
        messages.success(request, f"Paciente guardado: {obj.expediente}")
        return redirect("pacientes")
    titulo = f"Editar {paciente.expediente}" if pk else "Nuevo paciente"
    return render(request, "form.html", {"form": form, "titulo": titulo})
