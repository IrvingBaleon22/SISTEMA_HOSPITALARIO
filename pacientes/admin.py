from django.contrib import admin
from .models import Paciente
# Solo consulta: las altas y cambios se hacen en el sistema para que queden en bitácora
@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ("expediente", "__str__", "curp")
    search_fields = ("nombre", "apellido_paterno", "curp")
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
