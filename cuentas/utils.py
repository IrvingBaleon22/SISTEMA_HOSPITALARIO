from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import Bitacora

def roles(*permitidos):
    def decorador(vista):
        @wraps(vista)
        @login_required
        def envoltura(request, *args, **kwargs):
            if not request.user.tiene_rol(*permitidos):
                raise PermissionDenied
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador

def registrar(usuario, accion, obj, campos=()):
    Bitacora.objects.create(usuario=usuario, accion=accion, tabla=obj._meta.db_table,
                            registro_id=obj.pk, detalle=", ".join(campos))
