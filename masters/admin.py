from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Company, BankAccount, InternalPIC


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "acronym", "phone")
    search_fields = ("code", "name", "acronym", "phone")
    list_filter = ("code",)
    ordering = ("code",)
    fieldsets = (
        ("Basic Info", {
            "fields": ("code", "name", "acronym")
        }),
        ("Contact", {
            "fields": ("phone", "address")
        }),
    )


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("bank_name", "account_number", "account_holder", "company")
    search_fields = ("bank_name", "account_number", "account_holder", "company__name", "company__code")
    list_filter = ("company", "bank_name")
    ordering = ("company", "bank_name")


@admin.register(InternalPIC)
class InternalPICAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "position")
    search_fields = ("name", "phone", "email", "position")
    list_filter = ("position",)
    ordering = ("name",)
