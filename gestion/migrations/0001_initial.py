# Initial schema for clinical records, pharmacy and inpatient admissions.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ('citas', '0002_initial'),
        ('pacientes', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(name='Medicamento', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('nombre', models.CharField(max_length=120)), ('presentacion', models.CharField(blank=True, max_length=100)),
            ('concentracion', models.CharField(blank=True, max_length=80)), ('existencia', models.PositiveIntegerField(default=0)),
            ('existencia_minima', models.PositiveIntegerField(default=5)), ('activo', models.BooleanField(default=True)),
        ], options={'ordering': ['nombre']}),
        migrations.CreateModel(name='Consulta', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('fecha', models.DateTimeField(default=django.utils.timezone.now)), ('motivo', models.TextField()),
            ('sintomas', models.TextField(blank=True)), ('diagnostico', models.TextField()), ('tratamiento', models.TextField(blank=True)),
            ('notas', models.TextField(blank=True)),
            ('creado_por', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ('cita', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='consulta', to='citas.cita')),
            ('medico', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='consultas', to='citas.medico')),
            ('paciente', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='consultas', to='pacientes.paciente')),
        ], options={'ordering': ['-fecha'], 'verbose_name': 'consulta clínica', 'verbose_name_plural': 'consultas clínicas'}),
        migrations.CreateModel(name='Ingreso', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('habitacion', models.CharField(max_length=30)), ('cama', models.CharField(blank=True, max_length=20)),
            ('fecha_ingreso', models.DateTimeField(default=django.utils.timezone.now)), ('fecha_alta', models.DateTimeField(blank=True, null=True)),
            ('motivo', models.TextField()), ('estado', models.CharField(choices=[('INTERNADO', 'Internado'), ('ALTA', 'Alta'), ('TRASLADO', 'Traslado')], default='INTERNADO', max_length=12)),
            ('observaciones', models.TextField(blank=True)),
            ('medico', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='citas.medico')),
            ('paciente', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='pacientes.paciente')),
        ], options={'ordering': ['-fecha_ingreso']}),
        migrations.CreateModel(name='Receta', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('dosis', models.CharField(max_length=120)), ('frecuencia', models.CharField(max_length=120)),
            ('duracion', models.CharField(max_length=80)), ('indicaciones', models.TextField(blank=True)), ('cantidad', models.PositiveIntegerField(default=1)),
            ('consulta', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='recetas', to='gestion.consulta')),
            ('medicamento', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='gestion.medicamento')),
        ], options={'verbose_name': 'receta', 'verbose_name_plural': 'recetas'}),
    ]
