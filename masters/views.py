from django.shortcuts import render

# Create your views here.
# masters/views.py
from django.shortcuts import render, redirect
from .models import Company, BankAccount, InternalPIC
from .forms import CompanyForm, BankAccountForm, InternalPICForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

def master_index(request):
    return render(request, "masters/list.html", {
        "companies": Company.objects.all(),
        "bank_accounts": BankAccount.objects.select_related("company"),
        "pics": InternalPIC.objects.all(),
    })


def company_create(request):
    form = CompanyForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            c = form.save()
            return JsonResponse({
                "success": True,
                "id": c.id,
                "code": c.code,
                "name": c.name,
                "acronym": c.acronym,
                "phone": c.phone,
                "address": c.address,
            })

        return JsonResponse({"success": False, "errors": form.errors})

    return JsonResponse({"success": False})


def company_update(request, pk):
    company = get_object_or_404(Company, pk=pk)
    form = CompanyForm(request.POST or None, instance=company)

    if request.method == "POST":
        if form.is_valid():
            c = form.save()
            return JsonResponse({
                "success": True,
                "id": c.id,
                "code": c.code,
                "name": c.name,
                "acronym": c.acronym,
                "phone": c.phone,
                "address": c.address,
            })

        return JsonResponse({"success": False, "errors": form.errors})

    return JsonResponse({"success": False})


def company_delete(request, pk):
    company = get_object_or_404(Company, pk=pk)

    if request.method == "POST":
        company.delete()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False})

def bank_create(request):
    if request.method == "POST":
        company_id = request.POST.get("company")
        bank_name = request.POST.get("bank_name")
        account_number = request.POST.get("account_number")
        account_holder = request.POST.get("account_holder")

        if not all([company_id, bank_name, account_number, account_holder]):
            return JsonResponse({"success": False})

        bank = BankAccount.objects.create(
            company_id=company_id,
            bank_name=bank_name,
            account_number=account_number,
            account_holder=account_holder
        )

        return JsonResponse({
            "success": True,
            "id": bank.id,
            "company": bank.company.code,
            "bank_name": bank.bank_name,
            "account_number": bank.account_number,
            "account_holder": bank.account_holder,
        })


def bank_update(request, pk):
    if request.method == "POST":
        bank = get_object_or_404(BankAccount, pk=pk)

        bank.company_id = request.POST.get("company")
        bank.bank_name = request.POST.get("bank_name")
        bank.account_number = request.POST.get("account_number")
        bank.account_holder = request.POST.get("account_holder")
        bank.save()

        return JsonResponse({
            "success": True,
            "id": bank.id,
            "company": bank.company.code,
            "bank_name": bank.bank_name,
            "account_number": bank.account_number,
            "account_holder": bank.account_holder,
        })


def bank_delete(request, pk):
    if request.method == "POST":
        bank = get_object_or_404(BankAccount, pk=pk)
        bank.delete()
        return JsonResponse({"success": True})

def pic_create(request):
    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        email = request.POST.get("email")
        position = request.POST.get("position")
        signature_image = request.FILES.get("signature_image")

        if not all([name, phone]):
            return JsonResponse({"success": False, "error": "Name & phone required"})

        pic = InternalPIC.objects.create(
            name=name,
            phone=phone,
            email=email,
            position=position,
            signature_image=signature_image
        )

        return JsonResponse({
            "success": True,
            "id": pic.id,
            "name": pic.name,
            "phone": pic.phone,
            "email": pic.email,
            "position": pic.position,
            "signature_image": pic.signature_image.url if pic.signature_image else None,
        })


def pic_update(request, pk):
    if request.method == "POST":
        pic = get_object_or_404(InternalPIC, pk=pk)

        pic.name = request.POST.get("name")
        pic.phone = request.POST.get("phone")
        pic.email = request.POST.get("email")
        pic.position = request.POST.get("position")

        if request.FILES.get("signature_image"):
            pic.signature_image = request.FILES.get("signature_image")

        pic.save()

        return JsonResponse({
            "success": True,
            "id": pic.id,
            "name": pic.name,
            "phone": pic.phone,
            "email": pic.email,
            "position": pic.position,
            "signature_image": pic.signature_image.url if pic.signature_image else None,
        })



def pic_delete(request, pk):
    if request.method == "POST":
        pic = get_object_or_404(InternalPIC, pk=pk)
        pic.delete()
        return JsonResponse({"success": True})

from .models import Company, BankAccount, InternalPIC

def company_table_partial(request):
    companies = Company.objects.all()
    return render(request, "masters/company_table.html", {
        "companies": companies
    })

def bank_table_partial(request):
    bank_accounts = BankAccount.objects.select_related("company")
    return render(request, "masters/bank_table.html", {
        "bank_accounts": bank_accounts
    })


def pic_table_partial(request):
    pics = InternalPIC.objects.all()
    return render(request, "masters/pic_table.html", {
        "pics": pics
    })
