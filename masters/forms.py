from django import forms
from .models import Company, BankAccount, InternalPIC


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["code", "name", "acronym", "phone", "address"]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "acronym": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class BankAccountForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ["company", "bank_name", "account_number", "account_holder"]
        widgets = {
            "company": forms.Select(attrs={"class": "form-select"}),
            "bank_name": forms.TextInput(attrs={"class": "form-control"}),
            "account_number": forms.TextInput(attrs={"class": "form-control"}),
            "account_holder": forms.TextInput(attrs={"class": "form-control"}),
        }


class InternalPICForm(forms.ModelForm):
    class Meta:
        model = InternalPIC
        fields = ["name", "phone", "email", "position", "signature_image"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "position": forms.TextInput(attrs={"class": "form-control"}),
        }
