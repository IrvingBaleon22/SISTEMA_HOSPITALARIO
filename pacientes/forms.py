from django import forms
from django.utils import timezone
from .models import Paciente

class PacienteForm(forms.ModelForm):
    curp = forms.CharField(label="CURP", max_length=18, required=False,
                           validators=Paciente._meta.get_field("curp").validators)

    class Meta:
        model = Paciente
        exclude = []
        widgets = {"fecha_nacimiento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                   "alergias": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # La CURP se captura en cualquier caso y se guarda en mayúsculas
        self.fields["curp"].to_python = lambda v: (v or "").strip().upper()

    def clean_fecha_nacimiento(self):
        f = self.cleaned_data["fecha_nacimiento"]
        if f > timezone.localdate():
            raise forms.ValidationError("No puede ser una fecha futura.")
        return f
