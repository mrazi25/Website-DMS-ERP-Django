from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from .forms import ClientForm
from django.contrib.auth.decorators import login_required
from .models import Client

@login_required
def client_list(request):
    clients = Client.objects.all().order_by("name")
    return render(request, "clients/list.html", {"clients": clients})


@login_required
def client_create(request):
    form = ClientForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("client-list")
    return render(request, "clients/form.html", {
        "form": form,
        "title": "New Client"
    })


@login_required
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)
    form = ClientForm(request.POST or None, instance=client)
    if form.is_valid():
        form.save()
        return redirect("client-list")
    return render(request, "clients/form.html", {
        "form": form,
        "title": "Edit Client"
    })


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        client.delete()
        return redirect("client-list")
    return render(request, "clients/delete.html", {
        "client": client
    })
