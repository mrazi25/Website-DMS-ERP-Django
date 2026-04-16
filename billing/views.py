# ==============================
# STANDARD LIBRARY
# ==============================
import base64
from datetime import timezone
import mimetypes
import urllib.parse
from decimal import Decimal

# ==============================
# DJANGO CORE
# ==============================
from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.text import slugify

# ==============================
# THIRD PARTY
# ==============================
import requests

# ==============================
# LOCAL APP
# ==============================
from .models import Quotation, Invoice, QuotationFile
from .forms import (
    AnekaPerbaikanQuotationForm,
    AnekaPerbaikanComponentFormSet
)


import os
from dotenv import load_dotenv

load_dotenv()

SCRIPT_URL = os.getenv("SCRIPT_URL")

@login_required
def aneka_perbaikan_create(request):
    """
    View untuk membuat Quotation tipe ANEKA_PERBAIKAN.

    Flow:
    1. Render form (GET)
    2. Validasi form + formset (POST)
    3. Simpan quotation (parent)
    4. Simpan component (child / inline formset)
    5. Redirect ke halaman detail
    """

    # ==============================
    # HANDLE POST (SUBMIT FORM)
    # ==============================
    if request.method == "POST":

        # Form utama (Quotation)
        form = AnekaPerbaikanQuotationForm(request.POST)

        # Formset untuk multiple component
        formset = AnekaPerbaikanComponentFormSet(
            request.POST,
            request.FILES
        )

        # ==============================
        # VALIDASI
        # ==============================
        if form.is_valid() and formset.is_valid():

            # ==============================
            # SAVE QUOTATION (BELUM COMMIT)
            # ==============================
            quotation = form.save(commit=False)

            # Set tipe quotation secara eksplisit
            quotation.quotation_type = "ANEKA_PERBAIKAN"

            # ⚠️ CATATAN:
            # Sebenarnya slug sudah di-handle di model.save()
            # Jadi bagian ini redundant kecuali kamu override logic model
            if not quotation.slug:
                quotation.slug = slugify(quotation.quotation_no)

            # Simpan ke database (akan trigger:
            # - generate quotation_no
            # - generate slug jika kosong
            quotation.save()

            # ==============================
            # SAVE FORMSET (CHILD OBJECT)
            # ==============================
            # Assign parent ke formset
            formset.instance = quotation

            # Simpan semua component
            formset.save()

            # ==============================
            # SUCCESS FEEDBACK
            # ==============================
            messages.success(
                request,
                "Quotation Aneka Perbaikan berhasil dibuat."
            )

            # ==============================
            # REDIRECT KE DETAIL
            # ==============================
            # Menggunakan id + slug (canonical URL)
            return redirect(
                "quotation-aneka-perbaikan-detail",
                id=quotation.id,
                slug=quotation.slug
            )

    # ==============================
    # HANDLE GET (INITIAL LOAD)
    # ==============================
    else:
        # Form kosong
        form = AnekaPerbaikanQuotationForm()

        # Formset kosong
        formset = AnekaPerbaikanComponentFormSet()

    # ==============================
    # RENDER TEMPLATE
    # ==============================
    return render(
        request,
        "billing/quotation/aneka_perbaikan/form.html",
        {
            "form": form,
            "formset": formset,
            "title": "New Aneka Perbaikan",
            "is_update": False,
        }
    )


@login_required
def aneka_perbaikan_update(request, id, slug):
    """
    View untuk meng-update Quotation tipe ANEKA_PERBAIKAN.

    Flow:
    1. Ambil object berdasarkan id
    2. Validasi slug (canonical URL)
    3. Cek apakah masih editable (status = draft)
    4. Handle POST (update data)
    5. Handle GET (render form existing data)
    """

    # ==============================
    # FETCH OBJECT
    # ==============================
    quotation = get_object_or_404(
        Quotation,
        id=id,
        slug=slug,
        quotation_type="ANEKA_PERBAIKAN"
    )

    # ==============================
    # SLUG VALIDATION (CANONICAL URL)
    # ==============================
    # Jika slug tidak sesuai, redirect ke URL yang benar
    # → penting untuk SEO + konsistensi URL
    if quotation.slug != slug:
        return redirect(
            "quotation-aneka-perbaikan-detail",
            id=quotation.id,
            slug=quotation.slug
        )

    # ==============================
    # LOCK DATA (BUSINESS RULE)
    # ==============================
    # Hanya quotation dengan status "draft" yang boleh diedit
    # if quotation.status != "draft":
    #     messages.warning(request, "Quotation ini tidak dapat diedit.")
    #     return redirect(
    #         "quotation-aneka-perbaikan-detail",
    #         id=quotation.id,
    #         slug=quotation.slug
    #     )

    # ==============================
    # HANDLE POST (UPDATE)
    # ==============================
    if request.method == "POST":

        # Form utama (Quotation)
        form = AnekaPerbaikanQuotationForm(
            request.POST,
            instance=quotation
        )

        # Formset untuk komponen (child object)
        formset = AnekaPerbaikanComponentFormSet(
            request.POST,
            request.FILES,
            instance=quotation
        )

        # ==============================
        # VALIDASI
        # ==============================
        if form.is_valid() and formset.is_valid():

            # Gunakan transaction untuk menjaga konsistensi data
            # → jika salah satu gagal, semua rollback
            with transaction.atomic():

                # ==============================
                # SAVE PARENT
                # ==============================
                quotation = form.save()

                # ==============================
                # SAVE CHILD (COMPONENTS)
                # ==============================
                components = formset.save(commit=False)

                # Save / update semua component
                for comp in components:
                    comp.quotation = quotation
                    comp.save()

                # Handle delete dari formset
                for obj in formset.deleted_objects:
                    obj.delete()

            # ==============================
            # SUCCESS FEEDBACK
            # ==============================
            messages.success(
                request,
                "Quotation Aneka Perbaikan berhasil diperbarui."
            )

            # ==============================
            # REDIRECT KE DETAIL
            # ==============================
            return redirect(
                "quotation-aneka-perbaikan-detail",
                id=quotation.id,
                slug=quotation.slug
            )

        else:
            # ==============================
            # DEBUG VALIDATION ERROR
            # ==============================
            print(form.errors)
            print(formset.errors)
            print(formset.non_form_errors())

    # ==============================
    # HANDLE GET (INITIAL LOAD)
    # ==============================
    else:
        # Load existing data ke form
        form = AnekaPerbaikanQuotationForm(instance=quotation)

        # Load existing components
        formset = AnekaPerbaikanComponentFormSet(instance=quotation)

    # ==============================
    # RENDER TEMPLATE
    # ==============================
    return render(
        request,
        "billing/quotation/aneka_perbaikan/form.html",
        {
            "form": form,
            "formset": formset,
            "quotation": quotation,
            "title": "Edit Aneka Perbaikan",
            "is_update": True,
        }
    )


@login_required
def aneka_perbaikan_delete(request, id, slug):
    """
    View untuk menghapus Quotation tipe ANEKA_PERBAIKAN.

    Flow:
    1. Ambil object berdasarkan id
    2. Validasi slug (canonical URL)
    3. (Optional) Cek apakah boleh dihapus (status)
    4. GET  -> tampilkan halaman konfirmasi
    5. POST -> lakukan delete
    """

    # ==============================
    # FETCH OBJECT
    # ==============================
    quotation = get_object_or_404(
        Quotation,
        id=id,
        quotation_type="ANEKA_PERBAIKAN"
    )

    # ==============================
    # SLUG VALIDATION
    # ==============================
    # Pastikan URL yang diakses adalah canonical URL
    # Jika slug tidak sesuai → redirect ke URL yang benar
    if quotation.slug != slug:
        return redirect(
            "quotation-aneka-perbaikan-detail",
            id=quotation.id,
            slug=quotation.slug
        )

    # ==============================
    # OPTIONAL: BUSINESS RULE (LOCK)
    # ==============================
    # Disarankan aktifkan ini di production
    # agar data yang sudah diproses tidak bisa dihapus
    #
    # if quotation.status != "draft":
    #     messages.warning(
    #         request,
    #         "Quotation ini tidak dapat dihapus."
    #     )
    #     return redirect(
    #         "quotation-aneka-perbaikan-detail",
    #         id=quotation.id,
    #         slug=quotation.slug
    #     )

    # ==============================
    # HANDLE DELETE (POST)
    # ==============================
    if request.method == "POST":

        # Hapus quotation (cascade ke component & file)
        quotation.delete()

        # Feedback ke user
        messages.success(
            request,
            "Quotation Aneka Perbaikan berhasil dihapus."
        )

        # Redirect ke list
        return redirect("quotation-list")

    # ==============================
    # HANDLE GET (CONFIRMATION PAGE)
    # ==============================
    return render(
        request,
        "billing/quotation/aneka_perbaikan/delete.html",
        {
            "quotation": quotation
        }
    )


@login_required
def aneka_perbaikan_detail(request, id, slug):
    """
    View untuk menampilkan detail Quotation tipe ANEKA_PERBAIKAN.

    Flow:
    1. Ambil quotation + prefetch components
    2. Validasi slug (canonical URL)
    3. Render halaman detail
    """

    # ==============================
    # FETCH OBJECT + OPTIMIZATION
    # ==============================
    # prefetch_related digunakan karena relasi one-to-many (components)
    # → menghindari N+1 query saat akses di template
    quotation = get_object_or_404(
        Quotation.objects.prefetch_related("aneka_components"),
        id=id,
        quotation_type="ANEKA_PERBAIKAN"
    )

    # ==============================
    # SLUG VALIDATION (CANONICAL URL)
    # ==============================
    # Jika slug tidak sesuai → redirect ke URL yang benar
    if quotation.slug != slug:
        return redirect(quotation.get_absolute_url())

    # ==============================
    # RENDER TEMPLATE
    # ==============================
    return render(
        request,
        "billing/quotation/aneka_perbaikan/detail.html",
        {
            "quotation": quotation,

            # NOTE:
            # Tidak perlu .all() lagi sebenarnya, karena sudah diprefetch
            # tapi tetap eksplisit lebih readable
            "components": quotation.aneka_components.all(),
        }
    )


@login_required
def aneka_perbaikan_send(request, id, slug):
    """
    View untuk mengirim quotation via WhatsApp.

    Flow:
    1. Ambil quotation (id + slug → aman & konsisten)
    2. Validasi PDF tersedia
    3. Validasi client & nomor HP
    4. Update status (draft → sent)
    5. Format nomor & message
    6. Redirect ke WhatsApp URL
    """

    # ==============================
    # FETCH OBJECT
    # ==============================
    quotation = get_object_or_404(
        Quotation,
        id=id,
        slug=slug,
        quotation_type="ANEKA_PERBAIKAN"
    )

    # ==============================
    # VALIDASI FILE PDF
    # ==============================
    quotation_file = quotation.files.filter(file_type="quotation").first()

    if not quotation_file:
        messages.error(
            request,
            "PDF belum dibuat. Silakan export PDF terlebih dahulu."
        )
        return redirect(quotation.get_absolute_url())

    # ==============================
    # VALIDASI CLIENT & PHONE
    # ==============================
    if not quotation.client or not quotation.client.phone:
        messages.error(
            request,
            "Nomor telepon client tidak tersedia."
        )
        return redirect(quotation.get_absolute_url())

    pdf_url = quotation_file.file_url

    # ==============================
    # UPDATE STATUS
    # ==============================
    # hanya update jika masih draft (idempotent behavior)
    if quotation.status == "draft":
        quotation.status = "sent"
        quotation.save(update_fields=["status"])

    # ==============================
    # NORMALISASI NOMOR TELEPON
    # ==============================
    phone = (
        quotation.client.phone
        .replace("+", "")
        .replace(" ", "")
        .replace("-", "")
    )

    # konversi format lokal → internasional (Indonesia)
    if phone.startswith("08"):
        phone = "62" + phone[1:]

    # validasi basic (hanya digit)
    if not phone.isdigit():
        messages.error(request, "Format nomor telepon tidak valid.")
        return redirect(quotation.get_absolute_url())

    # ==============================
    # BUILD MESSAGE
    # ==============================
    message = f"""
Halo Bapak/Ibu {quotation.client.name},

Berikut kami sampaikan quotation
No: {quotation.quotation_no}

Silakan unduh melalui link berikut:
{pdf_url}

Terima kasih.
""".strip()

    encoded_message = urllib.parse.quote(message)

    # ==============================
    # REDIRECT KE WHATSAPP
    # ==============================
    wa_url = f"https://wa.me/{phone}?text={encoded_message}"

    return redirect(wa_url)


@login_required
def send_bulk_quotation(request):
    """
    Mengirim multiple quotation ke WhatsApp (harus 1 client).

    Flow:
    1. Ambil & validasi ids
    2. Ambil queryset (optimized)
    3. Validasi semua quotation (client, PDF)
    4. Update status → sent
    5. Format nomor & message
    6. Redirect ke WhatsApp
    """

    # ==============================
    # AMBIL IDS
    # ==============================
    ids = request.GET.get("ids")
    if not ids:
        return HttpResponseBadRequest("No quotation selected")

    # ==============================
    # SANITIZE IDS
    # ==============================
    try:
        id_list = [int(i) for i in ids.split(",") if i.strip()]
    except ValueError:
        return HttpResponseBadRequest("Invalid ID format")

    # ==============================
    # FETCH DATA (OPTIMIZED)
    # ==============================
    quotations = (
        Quotation.objects
        .select_related("client")
        .prefetch_related("files")
        .filter(id__in=id_list, quotation_type="ANEKA_PERBAIKAN")
    )

    if not quotations.exists():
        return HttpResponseBadRequest("Invalid quotation")

    # ==============================
    # VALIDASI CLIENT
    # ==============================
    client = quotations.first().client

    if not client:
        messages.error(request, "Client tidak ditemukan.")
        return redirect("quotation-list")

    # semua quotation harus client yang sama
    if quotations.exclude(client=client).exists():
        messages.error(
            request,
            "Quotation harus untuk client yang sama."
        )
        return redirect("quotation-list")

    # ==============================
    # VALIDASI PHONE
    # ==============================
    if not client.phone:
        messages.error(request, "Nomor telepon client tidak tersedia.")
        return redirect("quotation-list")

    # ==============================
    # VALIDASI SEMUA QUOTATION
    # ==============================
    lines = []

    for q in quotations:

        # gunakan property → lebih clean
        if not q.pdf_file:
            messages.error(
                request,
                f"Quotation {q.quotation_no} belum punya PDF."
            )
            return redirect("quotation-list")

        lines.append(
            f"- {q.quotation_no}\n  {q.pdf_url}"
        )

    # ==============================
    # UPDATE STATUS (SETELAH VALID)
    # ==============================
    quotations.update(status="sent")

    # ==============================
    # NORMALISASI NOMOR
    # ==============================
    phone = (
        client.phone
        .replace("+", "")
        .replace(" ", "")
        .replace("-", "")
        .replace("(", "")
        .replace(")", "")
    )

    if phone.startswith("08"):
        phone = "62" + phone[1:]

    if not phone.isdigit():
        messages.error(request, "Format nomor telepon tidak valid.")
        return redirect("quotation-list")

    # ==============================
    # BUILD MESSAGE
    # ==============================
    message = f"""
Halo Bapak/Ibu {client.name},

Berikut kami sampaikan beberapa quotation:

{chr(10).join(lines)}

Terima kasih.
""".strip()

    encoded = urllib.parse.quote(message)

    # ==============================
    # REDIRECT WA
    # ==============================
    wa_url = f"https://wa.me/{phone}?text={encoded}"

    return redirect(wa_url)


@login_required
@require_POST
def aneka_perbaikan_pdf(request, id, slug):
    """
    Generate PDF via Google Apps Script.

    Flow:
    1. Ambil quotation + prefetch
    2. Validasi data wajib
    3. Build payload (items + images)
    4. Call external service (Apps Script)
    5. Simpan/update file metadata
    6. Return JSON response
    """

    # ==============================
    # FETCH (OPTIMIZED)
    # ==============================
    quotation = get_object_or_404(
        Quotation.objects
            .select_related("client", "company", "bank_account", "internal_pic")
            .prefetch_related("aneka_components"),
        id=id,
        slug=slug,
        quotation_type="ANEKA_PERBAIKAN"
    )

    # ==============================
    # VALIDATION
    # ==============================
    if not quotation.internal_pic:
        return JsonResponse({
            "success": False,
            "error": "Internal PIC belum ditentukan"
        }, status=400)

    if not quotation.aneka_components.exists():
        return JsonResponse({
            "success": False,
            "error": "Quotation belum memiliki item."
        }, status=400)

    # ==============================
    # BASE PAYLOAD
    # ==============================
    payload = {
        "tanggal": quotation.date.strftime("%d/%m/%Y"),
        "pic": quotation.client.pic if quotation.client else "",
        "perusahaan": quotation.client.name if quotation.client else "",
        "pic_internal": quotation.internal_pic.name,
        "company_identity": quotation.company.acronym if quotation.company else "",
        "bank_account": quotation.bank_account.account_number if quotation.bank_account else "",
        "quotation_no": quotation.quotation_no,
        "quotation_type": quotation.quotation_type,
        "alamat": quotation.client.address if quotation.client else "",
        "deskripsi": quotation.description or "",
        "notes": quotation.notes or "",
        "harga_total": f"Rp{quotation.total_amount:,.0f}".replace(",", "."),
        "items": [],
        "images": [],
        "has_images": False
    }

    # ==============================
    # ITEMS & IMAGES
    # ==============================
    for c in quotation.aneka_components.all():

        payload["items"].append({
            "gerai": c.nama_toko,
            "uraian": c.deskripsi_pekerjaan,
            "qty": c.kuantitas,
            "harga": f"Rp{c.harga:,.0f}".replace(",", "."),
            "subtotal": f"Rp{(c.harga * c.kuantitas):,.0f}".replace(",", ".")
        })

        # ==========================
        # HANDLE IMAGE (SAFE)
        # ==========================
        if c.gambar:
            payload["has_images"] = True

            try:
                with c.gambar.open("rb") as f:

                    # ⚠️ SIZE LIMIT (prevent payload overload)
                    if c.gambar.size > 2 * 1024 * 1024:  # 2MB
                        return JsonResponse({
                            "success": False,
                            "error": f"Gambar {c.nama_toko} terlalu besar (max 2MB)"
                        }, status=400)

                    mime, _ = mimetypes.guess_type(c.gambar.name)
                    mime = mime or "image/jpeg"

                    payload["images"].append({
                        "base64": base64.b64encode(f.read()).decode(),
                        "mime": mime
                    })

            except Exception as e:
                return JsonResponse({
                    "success": False,
                    "error": f"Gagal membaca gambar: {str(e)}"
                }, status=500)

    # ==============================
    # CALL GOOGLE SCRIPT
    # ==============================
    try:
        response = requests.post(
            SCRIPT_URL,  # 🔥 jangan hardcode
            json=payload,
            timeout=60
        )

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        return JsonResponse({
            "success": False,
            "error": "Request timeout ke Google Script"
        }, status=504)

    except requests.exceptions.RequestException as e:
        return JsonResponse({
            "success": False,
            "error": f"Gagal menghubungi Google Script: {str(e)}"
        }, status=500)

    except ValueError:
        return JsonResponse({
            "success": False,
            "error": "Response dari Google Script bukan JSON"
        }, status=500)

    # ==============================
    # HANDLE RESPONSE
    # ==============================
    pdf_url = data.get("pdf_url")
    pdf_file_id = data.get("pdf_file_id")
    doc_id = data.get("doc_id")

    if not pdf_url or not pdf_file_id:
        return JsonResponse({
            "success": False,
            "error": data.get("error", "PDF gagal dibuat")
        }, status=500)

    pdf_url = pdf_url.replace("?usp=drivesdk", "")

    # ==============================
    # SAVE FILE (ATOMIC SAFE)
    # ==============================
    QuotationFile.objects.update_or_create(
        quotation=quotation,
        file_type="quotation",
        defaults={
            "file_url": pdf_url,
            "file_name": f"{quotation.quotation_no}.pdf",
            "file_id": pdf_file_id,
            "doc_id": doc_id
        }
    )

    return JsonResponse({
        "success": True,
        "pdf_url": pdf_url
    })

@login_required
def quotation_type_select(request):
    """
    Halaman untuk memilih tipe quotation.

    Pure view:
    - Tidak ada query DB
    - Hanya render template
    """
    return render(request, "billing/quotation/type_select.html")


@login_required
def quotation_list(request):
    """
    Menampilkan daftar semua quotation.

    Flow:
    1. Ambil data quotation (optimized query)
    2. Kirim ke template
    """

    # ==============================
    # FETCH DATA (OPTIMIZED)
    # ==============================
    quotations = (
        Quotation.objects
        .select_related(
            "client",          # sering dipakai (nama, phone)
            "company",         # biasanya tampil di list
            "internal_pic"     # optional tapi sering dipakai
        )
        .prefetch_related(
            "files"            # untuk akses pdf_file / pdf_url
        )
        .order_by("-date")     # latest first
    )

    # ==============================
    # RENDER
    # ==============================
    return render(
        request,
        "billing/quotation/list.html",
        {
            "quotations": quotations
        }
    )


@login_required
@require_POST
def upload_accepted_quotation(request, id, slug):

    # =========================
    # FETCH OBJECT (STRICT MATCH)
    # =========================
    quotation = get_object_or_404(
        Quotation,
        id=id,
        slug=slug,
        quotation_type="ANEKA_PERBAIKAN"
    )

    file = request.FILES.get("accepted_document")

    # =========================
    # VALIDASI FILE
    # =========================
    if not file:
        return JsonResponse({
            "success": False,
            "error": "File tidak ditemukan"
        }, status=400)

    # enforce PDF only
    if file.content_type != "application/pdf":
        return JsonResponse({
            "success": False,
            "error": "File harus berupa PDF"
        }, status=400)

    # max size 5MB
    if file.size > 5 * 1024 * 1024:
        return JsonResponse({
            "success": False,
            "error": "Ukuran file maksimal 5MB"
        }, status=400)

    # =========================
    # CONVERT BASE64
    # =========================
    try:
        file_bytes = file.read()
        file_base64 = base64.b64encode(file_bytes).decode("utf-8")
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": f"Gagal membaca file: {str(e)}"
        }, status=500)

    file_name = f"ACC_{quotation.quotation_no}.pdf"

    payload = {
        "action": "uploadAcceptedQuotation",
        "fileName": file_name,
        "mimeType": file.content_type,
        "fileData": file_base64
    }

    # =========================
    # CALL GOOGLE SCRIPT
    # =========================
    try:
        response = requests.post(
            SCRIPT_URL,
            json=payload,
            timeout=60
        )
        response.raise_for_status()

    except requests.exceptions.RequestException as e:
        return JsonResponse({
            "success": False,
            "error": f"Gagal upload ke server: {str(e)}"
        }, status=500)

    # =========================
    # PARSE RESPONSE
    # =========================
    try:
        data = response.json()
    except ValueError:
        return JsonResponse({
            "success": False,
            "error": "Apps Script tidak mengembalikan JSON",
            "raw": response.text
        }, status=500)

    if not data.get("success"):
        return JsonResponse({
            "success": False,
            "error": data.get("error", "Upload gagal")
        }, status=500)

    # =========================
    # SAVE FILE (ANTI DUPLICATE)
    # =========================
    QuotationFile.objects.update_or_create(
        quotation=quotation,
        file_type="acc",
        defaults={
            "file_url": data.get("fileUrl"),
            "file_name": data.get("fileName"),
        }
    )

    # =========================
    # UPDATE STATUS
    # =========================
    if quotation.status != "approved":
        quotation.status = "approved"
        quotation.save(update_fields=["status"])

    return JsonResponse({
        "success": True,
        "fileUrl": data.get("fileUrl")
    })


@login_required
@require_POST
def delete_quotation_file(request, id, slug, file_id):

    # =========================
    # FETCH QUOTATION (STRICT)
    # =========================
    quotation = get_object_or_404(
        Quotation,
        id=id,
        slug=slug,
        quotation_type="ANEKA_PERBAIKAN"
    )

    # =========================
    # FETCH FILE (HARUS MILIK QUOTATION INI)
    # =========================
    file = get_object_or_404(
        QuotationFile,
        id=file_id,
        quotation=quotation
    )

    # =========================
    # DELETE FILE DI GOOGLE DRIVE
    # =========================
    try:
        # delete PDF
        if file.file_id:
            requests.post(
                SCRIPT_URL,
                json={
                    "action": "deleteFile",
                    "fileId": file.file_id
                },
                timeout=30
            )

        # delete DOC (hanya quotation)
        if file.file_type == "quotation" and file.doc_id:
            requests.post(
                SCRIPT_URL,
                json={
                    "action": "deleteFile",
                    "fileId": file.doc_id
                },
                timeout=30
            )

    except requests.exceptions.RequestException as e:
        return JsonResponse({
            "success": False,
            "error": f"Gagal menghapus file di server: {str(e)}"
        }, status=500)

    # =========================
    # DELETE DB
    # =========================
    file.delete()

    return JsonResponse({"success": True})


from decimal import Decimal
from django.utils import timezone
from django.http import JsonResponse
import requests

SCRIPT_URL = "https://script.google.com/macros/s/AKfycbxrVKu1KcGYn_a0wIpuatkTW-CEwq83kdlSTrfcOgekcbLlZEo6As3ivJJSJUBD4-4-/exec"


@login_required
@require_POST
def create_invoice(request, id, slug):

    quotation = get_object_or_404(
        Quotation,
        id=id,
        slug=slug,
        quotation_type="ANEKA_PERBAIKAN"
    )

    component_ids = request.POST.getlist("components")

    if not component_ids:
        return JsonResponse({
            "success": False,
            "error": "Pilih minimal 1 item"
        }, status=400)

    # 🔥 VALID COMPONENT
    components = quotation.aneka_components.filter(id__in=component_ids)

    if not components.exists():
        return JsonResponse({
            "success": False,
            "error": "Item tidak valid"
        }, status=400)

    # =========================
    # HITUNG TOTAL
    # =========================
    adjustment = Decimal(request.POST.get("adjustment_amount", "0") or "0")
    adjustment_note = request.POST.get("adjustment_note", "")

    base_amount = sum(c.harga * c.kuantitas for c in components)
    final_amount = base_amount + adjustment

    if final_amount < 0:
        return JsonResponse({
            "success": False,
            "error": "Total invoice tidak boleh negatif"
        }, status=400)

    # =========================
    # CREATE INVOICE
    # =========================
    invoice = Invoice.objects.create(
        quotation=quotation,
        invoice_no=generate_invoice_number(quotation),
        base_amount=base_amount,
        adjustment_amount=adjustment,
        final_amount=final_amount,
        adjustment_note=adjustment_note
    )

    # 🔥 RELATE COMPONENT (WAJIB ADA FIELD invoice di model)
    components.update(invoice=invoice)

    # =========================
    # GENERATE PDF
    # =========================
    pdf_url, file_id, doc_id = generate_invoice_pdf(invoice, components)

    invoice.pdf_url = pdf_url
    invoice.save(update_fields=["pdf_url"])

    # simpan ke file table
    QuotationFile.objects.create(
        quotation=quotation,
        file_url=pdf_url,
        file_id=file_id,
        doc_id=doc_id,
        file_type="invoice",
        file_name=f"{invoice.invoice_no}.pdf"
    )

    return JsonResponse({
        "success": True,
        "pdf_url": pdf_url
    })


def generate_invoice_number(quotation):
    today = timezone.now()

    count = Invoice.objects.filter(
        quotation=quotation,
        invoice_date__year=today.year
    ).count() + 1

    return f"INV/{quotation.company.acronym}/{today.year}/{count:03d}"

def rupiah(value):
    return f"Rp{value:,.0f}".replace(",", ".")

def generate_invoice_pdf(invoice, components):

    quotation = invoice.quotation

    payload = {
        "action": "generateInvoice",

        # =========================
        # HEADER
        # =========================
        "tanggal": invoice.invoice_date.strftime("%d/%m/%Y"),
        "no_invoice": invoice.invoice_no,
        "pic": quotation.client.pic if quotation.client else "",
        "perusahaan": quotation.client.name if quotation.client else "",
        "alamat": quotation.client.address if quotation.client else "",
        "deskripsi": quotation.description or "",
        "catatan": invoice.adjustment_note or "",
        "penaggungjawab": quotation.internal_pic.name if quotation.internal_pic else "",

        # =========================
        # FINANCIAL
        # =========================
        "subtotal": rupiah(invoice.base_amount),
        "penyesuaian": rupiah(invoice.adjustment_amount),
        "total": rupiah(invoice.final_amount),

        "items": [],
        "images": [],
        "has_images": False
    }

    # =========================
    # ITEMS
    # =========================
    for c in components:
        payload["items"].append({
            "gerai": c.nama_toko,
            "uraian": c.deskripsi_pekerjaan,
            "qty": c.kuantitas,
            "harga": rupiah(c.harga),
            "hargaAcc": rupiah(c.harga)  # bisa beda nanti
        })

        # optional image
        if c.gambar:
            payload["has_images"] = True
            try:
                with c.gambar.open("rb") as f:
                    mime, _ = mimetypes.guess_type(c.gambar.name)
                    payload["images"].append({
                        "base64": base64.b64encode(f.read()).decode(),
                        "mime": mime or "image/jpeg"
                    })
            except:
                pass

    # =========================
    # CALL APPS SCRIPT
    # =========================
    try:
        response = requests.post(
            SCRIPT_URL,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.RequestException as e:
        raise Exception(f"Gagal koneksi Apps Script: {str(e)}")

    except ValueError:
        raise Exception("Response bukan JSON")

    if not data.get("success"):
        raise Exception(data.get("error", "Gagal generate invoice"))

    return (
        data.get("pdf_url"),
        data.get("pdf_file_id"),
        data.get("doc_id")
    )