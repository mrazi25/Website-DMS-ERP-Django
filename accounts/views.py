from django.shortcuts import render

# Create your views here.
from django.contrib.auth.views import LoginView
from django.contrib.auth.views import LogoutView
from .forms import DMSLoginForm


class DMSLoginView(LoginView):
    template_name = "auth/login.html"
    authentication_form = DMSLoginForm

class DMSLogoutView(LogoutView):
    next_page = "/accounts/login/"
