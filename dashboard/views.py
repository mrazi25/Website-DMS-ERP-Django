from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from clients.models import Client
from projects.models import Project
# from billing.models import Invoice

@login_required
def index(request):
    context = {
        "total_clients": Client.objects.count(),
        "total_projects": Project.objects.count(),
        # "unpaid_invoices": Invoice.objects.filter(status="unpaid").count(),
    }
    return render(request, "dashboard/index.html", context)
