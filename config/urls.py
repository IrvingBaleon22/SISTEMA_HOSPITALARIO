from django.contrib import admin
from django.contrib.auth import views as auth
from django.shortcuts import redirect
from django.urls import path,re_path
from django.shortcuts import render
from citas import views as c
from pacientes import views as p
from gestion import views as g

def admin_home(request):
 if request.user.is_authenticated and not request.user.is_staff:
  return redirect("inicio")
 return admin.site.admin_view(admin.site.index)(request)

def permission_denied(request, exception=None):
 return render(request,"403.html",status=403)

handler403="config.urls.permission_denied"

urlpatterns=[
 re_path(r"^admin/$",admin_home),path("admin/",admin.site.urls),path("entrar/",auth.LoginView.as_view(template_name="registration/login.html"),name="login"),path("salir/",auth.LogoutView.as_view(),name="logout"),path("",c.inicio,name="inicio"),
 path("pacientes/",p.lista,name="pacientes"),path("pacientes/nuevo/",p.editar,name="paciente_nuevo"),path("pacientes/<int:pk>/",p.editar,name="paciente_editar"),
 path("citas/",c.agenda,name="agenda"),path("citas/nueva/",c.editar,name="cita_nueva"),path("citas/<int:pk>/",c.editar,name="cita_editar"),
 path("consultas/",g.consultas,name="consultas"),path("consultas/nueva/",g.consulta_nueva,name="consulta_nueva"),path("farmacia/",g.farmacia,name="farmacia"),path("farmacia/nuevo/",g.medicamento_nuevo,name="medicamento_nuevo"),
 path("hospitalizacion/",g.ingresos,name="ingresos"),path("hospitalizacion/nuevo/",g.ingreso_nuevo,name="ingreso_nuevo"),path("reportes/",g.reporte,name="reportes"),path("administracion/medicos/",g.medicos,name="medicos"),path("administracion/medicos/nuevo/",g.medico_nuevo,name="medico_nuevo"),path("administracion/usuarios/",g.usuarios,name="usuarios"),path("administracion/usuarios/nuevo/",g.usuario_nuevo,name="usuario_nuevo"),path("administracion/bitacora/",g.bitacora,name="bitacora")]
