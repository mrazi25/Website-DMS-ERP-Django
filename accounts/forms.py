from django import forms
from django.contrib.auth.forms import AuthenticationForm


class DMSLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": (
                    "w-full rounded-lg border border-gray-300 "
                    "px-3 py-2 text-sm "
                    "focus:outline-none focus:ring-2 focus:ring-primary "
                    "focus:border-primary"
                ),
                "placeholder": "Username",
                "autocomplete": "username",
            }
        )
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": (
                    "w-full rounded-lg border border-gray-300 "
                    "px-3 py-2 text-sm "
                    "focus:outline-none focus:ring-2 focus:ring-primary "
                    "focus:border-primary"
                ),
                "placeholder": "Password",
                "autocomplete": "current-password",
            }
        )
    )
