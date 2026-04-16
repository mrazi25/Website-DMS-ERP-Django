from django.urls import path
from . import views


urlpatterns = [

    # ==============================
    # LIST & BULK
    # ==============================
    path("quotations/", views.quotation_list, name="quotation-list"),
    path("quotations/send-bulk/", views.send_bulk_quotation, name="quotation-send-bulk"),

    # ==============================
    # TYPE SELECTOR
    # ==============================
    path("quotations/type/", views.quotation_type_select, name="quotation-type-select"),

    # ==============================
    # VERIFY
    # ==============================
    # path("quotations/verify/<int:id>/", views.verify_quotation, name="quotation-verify"),

    # ==============================
    # ANEKA PERBAIKAN
    # ==============================
    path("quotations/aneka/new/", views.aneka_perbaikan_create, name="quotation-aneka-perbaikan-create"),

    path(
        "quotations/aneka/<int:id>/<slug:slug>/",
        views.aneka_perbaikan_detail,
        name="quotation-aneka-perbaikan-detail"
    ),

    path(
        "quotations/aneka/<int:id>/<slug:slug>/edit/",
        views.aneka_perbaikan_update,
        name="quotation-aneka-perbaikan-update"
    ),

    path(
        "quotations/aneka/<int:id>/<slug:slug>/delete/",
        views.aneka_perbaikan_delete,
        name="quotation-aneka-perbaikan-delete"
    ),

    # ===== ACTIONS =====
    path(
        "quotations/aneka/<int:id>/<slug:slug>/pdf/",
        views.aneka_perbaikan_pdf,
        name="quotation-aneka-perbaikan-pdf"
    ),

    path(
        "quotations/aneka/<int:id>/<slug:slug>/send/",
        views.aneka_perbaikan_send,
        name="quotation-aneka-perbaikan-send"
    ),

    path(
        "quotations/aneka/<int:id>/<slug:slug>/upload-acc/",
        views.upload_accepted_quotation,
        name="quotation-upload-acc"
    ),

    # ==============================
    # FILE MANAGEMENT
    # ==============================
    path(
        "quotation/<int:id>/<slug:slug>/file/<int:file_id>/delete/",
        views.delete_quotation_file,
        name="quotation-file-delete"
    ),

    path(
        "invoices/create/<int:id>/<slug:slug>/",
        views.create_invoice,
        name="invoice-create"
    ),
]