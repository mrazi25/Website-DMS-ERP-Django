from django.contrib import admin
from django.utils.html import format_html

# Register your models here.
# , Invoice
from .models import Quotation, QuotationItem, QuotationFile, AnekaPerbaikanComponent


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = (
        "quotation_no",
        "client",
        "status",
        "display_total",
        "created_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("quotation_no", "client__name")
    ordering = ("-created_at",)

    def display_total(self, obj):
        return obj.total_amount

    display_total.short_description = "Total"


# @admin.register(Invoice)
# class InvoiceAdmin(admin.ModelAdmin):
#     list_display = ('number', 'quotation', 'status', 'total', 'due_date')
#     list_filter = ('status',)


@admin.register(QuotationFile)
class QuotationFileAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "quotation_no",
        "file_type",
        "file_name",
        "file_link",
        "has_doc",
        "uploaded_at",
    )

    list_filter = (
        "file_type",
        "uploaded_at",
    )

    search_fields = (
        "quotation__quotation_no",
        "file_name",
        "file_id",
        "doc_id",
    )

    readonly_fields = (
        "file_link",
        "uploaded_at",
    )

    ordering = ("-uploaded_at",)

    # =========================
    # CUSTOM DISPLAY
    # =========================

    def quotation_no(self, obj):
        return obj.quotation.quotation_no
    quotation_no.short_description = "Quotation No"

    def file_link(self, obj):
        if obj.file_url:
            return format_html(
                '<a href="{}" target="_blank">Open File</a>',
                obj.file_url
            )
        return "-"
    file_link.short_description = "File"

    def has_doc(self, obj):
        return "✔" if obj.doc_id else "-"
    has_doc.short_description = "Docs"


@admin.register(AnekaPerbaikanComponent)
class AnekaPerbaikanComponentAdmin(admin.ModelAdmin):
    list_display = (
        "nama_toko",
        "quotation",
        "deskripsi_pekerjaan",
        "kuantitas",
        "harga",
        "urutan",
        "created_at",
    )

    list_filter = ("nama_toko", "created_at")
    search_fields = ("nama_toko", "deskripsi_pekerjaan")
    ordering = ("urutan",)
    readonly_fields = ("created_at",)

    fieldsets = (
        ("Informasi Toko", {
            "fields": ("quotation", "nama_toko")
        }),
        ("Detail Pekerjaan", {
            "fields": ("deskripsi_pekerjaan", "gambar")
        }),
        ("Harga & Kuantitas", {
            "fields": ("kuantitas", "harga", "urutan")
        }),
        ("Waktu", {
            "fields": ("created_at",)
        }),
    )