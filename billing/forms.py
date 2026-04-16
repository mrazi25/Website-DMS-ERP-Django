from django import forms
from django.forms import inlineformset_factory
from .models import Quotation, AnekaPerbaikanComponent
from masters.models import Company, BankAccount, InternalPIC


class AnekaPerbaikanQuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = [
            "client",
            "company",
            "bank_account",
            "internal_pic",
            "date",
            "description",
            "notes",
        ]
        widgets = {
            "client": forms.Select(attrs={"class": "form-select"}),
            "company": forms.Select(attrs={"class": "form-select"}),
            "bank_account": forms.Select(attrs={"class": "form-select"}),
            "internal_pic": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-control",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 1,
                    "placeholder": "Melakukan...",
                }
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Catatan tambahan (opsional)",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Placeholder
        self.fields["client"].empty_label = "Pilih Client"
        self.fields["company"].empty_label = "Pilih Company"
        self.fields["bank_account"].empty_label = "Pilih Bank"
        self.fields["internal_pic"].empty_label = "Pilih PIC Internal"

        # # Optional: awalnya kosong dulu bank
        # self.fields["bank_account"].queryset = BankAccount.objects.none()

        # # Kalau edit data lama
        # if self.instance.pk and self.instance.company:
        #     self.fields["bank_account"].queryset = BankAccount.objects.filter(
        #         company=self.instance.company
        #     )

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.quotation_type = "ANEKA_PERBAIKAN"
        if commit:
            instance.save()
        return instance

class AnekaPerbaikanComponentForm(forms.ModelForm):
    class Meta:
        model = AnekaPerbaikanComponent
        fields = [
            "nama_toko",
            "deskripsi_pekerjaan",
            "gambar",
            "kuantitas",
            "harga",
        ]
        widgets = {
            "nama_toko": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "PFM/KU/PM..."
                }
            ),
            "deskripsi_pekerjaan": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Melakukan..."
                }
            ),
            "gambar": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
            "kuantitas": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": "1",
                    "step": "1",
                    "value": "1"
                }
            ),
            "harga": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "1000",
                    "min": "0",
                    "placeholder": "Rp0",
                    "value": "500000"
                }
            )
        }

    def clean_harga(self):
        harga = self.cleaned_data.get("harga")
        if harga is None:
            raise forms.ValidationError("Harga wajib diisi.")
        if harga <= 0:
            raise forms.ValidationError("Harga harus lebih besar dari 0.")
        return harga

AnekaPerbaikanComponentFormSet = inlineformset_factory(
    Quotation,
    AnekaPerbaikanComponent,
    form=AnekaPerbaikanComponentForm,
    extra=1,
    can_delete=True,
    min_num=1,
    max_num=12,
    validate_min=True,
    validate_max=True,
)

