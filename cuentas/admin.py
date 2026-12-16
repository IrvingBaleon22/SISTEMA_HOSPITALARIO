from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Bitacora

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ("username", "first_name", "last_name", "rol", "is_active")
    fieldsets = UserAdmin.fieldsets + (("Hospital", {"fields": ("rol",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Hospital", {"fields": ("rol",)}),)

@admin.register(Bitacora)
class BitacoraAdmin(admin.ModelAdmin):
    list_display = ("fecha", "usuario", "accion", "tabla", "registro_id", "detalle")
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
