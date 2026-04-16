from django.urls import path
from . import views


urlpatterns = [
    path("", views.master_index, name="master-list"),

    # Company
    path("company/create/", views.company_create, name="company-create"),
    path("company/<int:pk>/update/", views.company_update, name="company-update"),
    path("company/<int:pk>/delete/", views.company_delete, name="company-delete"),
    path("company/partial/", views.company_table_partial, name="company-table-partial"),

    # Bank
    path("bank/create/", views.bank_create, name="bank-create"),
    path("bank/<int:pk>/update/", views.bank_update, name="bank-update"),
    path("bank/<int:pk>/delete/", views.bank_delete, name="bank-delete"),
    path("bank/partial/", views.bank_table_partial, name="bank-table-partial"),

    # PIC
    path("pic/create/", views.pic_create, name="pic-create"),
    path("pic/<int:pk>/update/", views.pic_update, name="pic-update"),
    path("pic/<int:pk>/delete/", views.pic_delete, name="pic-delete"),
    path("pic/partial/", views.pic_table_partial, name="pic-table-partial"),
]

