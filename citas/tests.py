from datetime import timedelta
from django.test import TestCase, override_settings
from django.utils import timezone
from cuentas.models import Usuario, Bitacora
from pacientes.models import Paciente
from citas.models import Cita, Medico
from gestion.models import Medicamento

@override_settings(SECURE_SSL_REDIRECT=False)
class FlujoTest(TestCase):
    def setUp(self):
        self.rec = Usuario.objects.create_user("recepcion", password="x", rol="RECEPCION")
        self.caja = Usuario.objects.create_user("caja", password="x", rol="CAJA")
        self.doc = Usuario.objects.create_user("doc", password="x", rol="MEDICO")
        self.medico = Medico.objects.create(usuario=self.doc, cedula="1234567", especialidad="General")
        self.client.force_login(self.rec)

    def alta(self, nombre, **extra):
        datos = {"nombre": nombre, "apellido_paterno": "Prueba", "fecha_nacimiento": "1990-05-10", "sexo": "F"}
        return self.client.post("/pacientes/nuevo/", {**datos, **extra})

    def cita(self, paciente, inicio):
        return self.client.post("/citas/nueva/", {"paciente": paciente.pk, "medico": self.medico.pk,
            "inicio": inicio.strftime("%Y-%m-%dT%H:%M"), "motivo": "Consulta", "estado": "PROGRAMADA"})

    def test_alta_y_bitacora(self):
        self.assertEqual(self.alta("Ana", curp="pegj900510mdfrrn09").status_code, 302)
        self.assertEqual(Paciente.objects.get().curp, "PEGJ900510MDFRRN09")
        self.assertEqual(Bitacora.objects.count(), 1)

    def test_curp(self):
        self.assertEqual(self.alta("Ana").status_code, 302)
        self.assertEqual(self.alta("Eva").status_code, 302)  # sin CURP se permite repetir
        self.alta("Lia", curp="PEGJ900510MDFRRN09")
        self.assertContains(self.alta("Mia", curp="PEGJ900510MDFRRN09"), "errorlist")
        self.assertContains(self.alta("Sol", curp="MAL"), "errorlist")
        self.assertEqual(Paciente.objects.count(), 3)

    def test_citas_no_se_empalman(self):
        self.alta("Ana"); self.alta("Eva")
        a, b = Paciente.objects.order_by("pk")
        base = timezone.localtime() + timedelta(days=2)
        self.assertEqual(self.cita(a, base).status_code, 302)
        self.assertContains(self.cita(b, base + timedelta(minutes=15)), "ya tiene una cita")
        self.assertEqual(self.cita(b, base + timedelta(minutes=30)).status_code, 302)
        self.assertEqual(Cita.objects.count(), 2)
        self.assertContains(self.client.get(f"/citas/?dia={base.date()}"), "Consulta")

    def test_permisos(self):
        self.client.force_login(self.caja)
        for url in ("/pacientes/", "/citas/", "/citas/nueva/"):
            self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.get("/pacientes/").status_code, 302)

    def test_pantallas(self):
        for url in ("/", "/pacientes/", "/pacientes/nuevo/", "/citas/", "/citas/nueva/", "/citas/?dia=x"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_medico_puede_usar_sus_modulos_y_no_recibe_enlaces_prohibidos(self):
        self.client.force_login(self.doc)
        for url in ("/", "/pacientes/", "/citas/", "/consultas/", "/consultas/nueva/", "/hospitalizacion/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertRedirects(self.client.get("/admin/"), "/", fetch_redirect_response=False)
        self.assertEqual(self.client.get("/citas/nueva/").status_code, 403)
        self.assertEqual(self.client.get("/pacientes/nuevo/").status_code, 403)
        self.assertNotContains(self.client.get("/citas/"), "Nueva cita")
        self.assertNotContains(self.client.get("/pacientes/"), "Registrar paciente")

    def test_medico_solo_ve_sus_citas_y_consultas(self):
        otro_usuario = Usuario.objects.create_user("doc2", password="x", rol="MEDICO")
        otro = Medico.objects.create(usuario=otro_usuario, cedula="7654321", especialidad="Pediatría")
        p1 = Paciente.objects.create(nombre="Paciente", apellido_paterno="Propio", fecha_nacimiento="1990-01-01", sexo="F")
        p2 = Paciente.objects.create(nombre="Paciente", apellido_paterno="Ajeno", fecha_nacimiento="1990-01-01", sexo="F")
        base = timezone.localtime() + timedelta(days=2)
        Cita.objects.create(paciente=p1, medico=self.medico, inicio=base, motivo="Control")
        Cita.objects.create(paciente=p2, medico=otro, inicio=base, motivo="Privada")
        self.client.force_login(self.doc)
        agenda = self.client.get(f"/citas/?dia={base.date()}")
        self.assertContains(agenda, "Propio")
        self.assertNotContains(agenda, "Ajeno")
        pacientes = self.client.get("/pacientes/")
        self.assertContains(pacientes, "Propio")
        self.assertNotContains(pacientes, "Ajeno")
        consulta = self.client.get("/consultas/nueva/")
        self.assertContains(consulta, "Propio")
        self.assertNotContains(consulta, "Ajeno")

    def test_usuario_y_perfil_medico_se_crean_desde_modulo(self):
        admin = Usuario.objects.create_user("adminapp", password="x", rol="ADMIN")
        self.client.force_login(admin)
        response = self.client.post("/administracion/usuarios/nuevo/", {
            "username": "medica_nueva", "first_name": "Ana", "last_name": "Prueba",
            "email": "ana@example.test", "rol": "MEDICO", "password1": "ClaveLarga-2026!",
            "password2": "ClaveLarga-2026!",
        })
        self.assertEqual(response.status_code, 302)
        nueva = Usuario.objects.get(username="medica_nueva")
        self.assertTrue(nueva.check_password("ClaveLarga-2026!"))
        response = self.client.post("/administracion/medicos/nuevo/", {
            "usuario": nueva.pk, "cedula": "9876543", "especialidad": "Medicina general", "consultorio": "A-2",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Medico.objects.filter(usuario=nueva).exists())

    def test_modulos_por_rol_y_alerta_de_inventario(self):
        farmacia = Usuario.objects.create_user("farmacia", password="x", rol="FARMACIA")
        enfermeria = Usuario.objects.create_user("enfermeria", password="x", rol="ENFERMERIA")
        admin = Usuario.objects.create_user("adminmod", password="x", rol="ADMIN")
        Medicamento.objects.create(nombre="Prueba stock", existencia=2, existencia_minima=5)
        Medicamento.objects.create(nombre="Inactivo", existencia=0, existencia_minima=5, activo=False)

        self.client.force_login(farmacia)
        for url in ("/farmacia/", "/farmacia/nuevo/", "/reportes/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertContains(self.client.get("/reportes/"), ">1</strong>")
        self.assertEqual(self.client.get("/pacientes/").status_code, 403)

        self.client.force_login(enfermeria)
        for url in ("/pacientes/", "/citas/", "/consultas/", "/hospitalizacion/", "/hospitalizacion/nuevo/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(self.client.get("/citas/nueva/").status_code, 403)

        self.client.force_login(admin)
        for url in ("/administracion/medicos/", "/administracion/usuarios/", "/administracion/bitacora/", "/farmacia/", "/reportes/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
