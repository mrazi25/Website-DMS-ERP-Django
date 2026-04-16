from django.urls import path
from .views import DMSLoginView, DMSLogoutView

urlpatterns = [
    path("login/", DMSLoginView.as_view(), name="login"),
    path("logout/", DMSLogoutView.as_view(), name="logout"),
]
