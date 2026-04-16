from django.urls import path
from . import views

urlpatterns = [
    path("", views.client_list, name="client-list"),
    path("create/", views.client_create, name="client-create"),
    path("<int:pk>/edit/", views.client_update, name="client-update"),
    path("<int:pk>/delete/", views.client_delete, name="client-delete"),
]
