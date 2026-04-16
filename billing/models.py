from django.db import models
from django.utils import timezone
from clients.models import Client
import os
import uuid
from datetime import datetime
from django.db.models import Sum
from masters.models import Company, BankAccount, InternalPIC
from django.utils.text import slugify
from django.urls import reverse


def aneka_perbaikan_image_path(instance, filename):
    ext = os.path.splitext(filename)[1]  # .jpg / .png
    filename = (
        f"aneka-perbaikan-"
        f"{instance.quotation.id if instance.quotation_id else 'new'}-"
        f"{uuid.uuid4().hex[:8]}"
        f"{ext}"
    )
    return f"quotation/aneka_perbaikan/{filename}"

from django.db import models
from django.utils import timezone
from django.db.models import Sum
from django.utils.text import slugify

class Quotation(models.Model):

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("sent", "Sent"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    TYPE_CHOICES = [
        ("ANEKA_PERBAIKAN", "Aneka Perbaikan"),
        ("REBRANDING_POLE", "Rebranding Pole Sign"),
        ("REBRANDING_NEON", "Rebranding Neon Sign"),
        ("REBRANDING_NEON_POLE", "Rebranding Neon & Pole Sign"),
    ]

    JOB_CODE_MAP = {
        "ANEKA_PERBAIKAN": "101",
        "REBRANDING_POLE": "102",
        "REBRANDING_NEON": "103",
        "REBRANDING_NEON_POLE": "104",
    }

    quotation_no = models.CharField(
        max_length=50,   # 🔥 dinaikkan (30 terlalu mepet)
        unique=True,
        blank=True
    )

    # 🔥 TAMBAHAN BARU (WAJIB untuk URL)
    slug = models.SlugField(
        max_length=100,
        unique=True,
        blank=True
    )

    client = models.ForeignKey(
        "clients.Client",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    company = models.ForeignKey(
        "masters.Company",
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    bank_account = models.ForeignKey(
        "masters.BankAccount",
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    internal_pic = models.ForeignKey(
        "masters.InternalPIC",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    quotation_type = models.CharField(
        max_length=50,
        choices=TYPE_CHOICES,
        default="ANEKA_PERBAIKAN"
    )

    date = models.DateField(default=timezone.now)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft"
    )

    notes = models.TextField(blank=True)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.quotation_no

    # ==============================
    # DERIVED DATA
    # ==============================
    @property
    def job_code(self):
        return self.JOB_CODE_MAP.get(self.quotation_type, "000")

    @property
    def total_amount(self):

        if self.quotation_type == "ANEKA_PERBAIKAN":
            return (
                self.aneka_components.aggregate(
                    total=Sum("harga")
                )["total"] or 0
            )

        return (
            self.items.aggregate(
                total=Sum("subtotal")
            )["total"] or 0
        )

    @property
    def pdf_file(self):
        return self.files.filter(
            file_type="quotation"
        ).order_by("-uploaded_at").first()

    @property
    def pdf_url(self):
        pdf = self.pdf_file
        return pdf.file_url if pdf else None

    @property
    def can_send(self):
        return (
            self.quotation_type == "ANEKA_PERBAIKAN"
            and self.pdf_file is not None
        )
    

    def get_absolute_url(self):
        return reverse(
            "quotation-aneka-perbaikan-detail",
            args=[self.id, self.slug]
        )

    # ==============================
    # SAVE LOGIC
    # ==============================
    def save(self, *args, **kwargs):

        # 🔥 VALIDASI PENTING
        if not self.company:
            raise ValueError("Company wajib diisi sebelum save quotation")

        # ==============================
        # GENERATE QUOTATION NO
        # ==============================
        if not self.quotation_no:

            year = timezone.now().year
            month = timezone.now().month
            prefix = self.company.acronym
            job_code = self.job_code
            suffix = "QUO"

            last = Quotation.objects.filter(
                company=self.company,
                quotation_type=self.quotation_type,
                quotation_no__contains=f"/{year}/"
            ).order_by("-id").first()

            if last:
                try:
                    last_number = int(last.quotation_no.split("/")[2])
                    next_number = last_number + 1
                except Exception:
                    next_number = 1
            else:
                next_number = 1

            self.quotation_no = (
                f"{prefix}/{job_code}/{next_number:03d}/"
                f"{month}/{year}/{suffix}"
            )

        # ==============================
        # GENERATE SLUG (ANTI ERROR)
        # ==============================
        if not self.slug:

            base_slug = slugify(
                self.quotation_no.replace("/", "-")
            )

            slug = base_slug
            counter = 1

            # 🔥 HANDLE DUPLICATE SLUG
            while Quotation.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

class AnekaPerbaikanComponent(models.Model):
    quotation = models.ForeignKey(
        Quotation,
        related_name="aneka_components",
        on_delete=models.CASCADE
    )

    invoice = models.ForeignKey(   # 🔥 TAMBAHAN
        "Invoice",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="components"
    )

    nama_toko = models.CharField(
        max_length=255
    )

    deskripsi_pekerjaan = models.TextField()

    gambar = models.ImageField(
        upload_to=aneka_perbaikan_image_path,
        null=True,
        blank=True
    )

    kuantitas = models.PositiveIntegerField(default=1)

    harga = models.IntegerField()

    harga_accepted = models.IntegerField(   # 🔥 TAMBAHAN
        null=True,
        blank=True
    )

    urutan = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["urutan"]

    def __str__(self):
        return f"{self.nama_toko} - {self.harga}"
    
class Invoice(models.Model):
    quotation = models.ForeignKey(   # 🔥 GANTI
        Quotation,
        related_name="invoices",
        on_delete=models.CASCADE
    )

    invoice_no = models.CharField(max_length=100, unique=True)
    invoice_date = models.DateField(auto_now_add=True)

    base_amount = models.DecimalField(max_digits=15, decimal_places=2)
    adjustment_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    final_amount = models.DecimalField(max_digits=15, decimal_places=2)

    adjustment_note = models.TextField(blank=True)

    pdf_url = models.URLField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_no

class QuotationItem(models.Model):
    quotation = models.ForeignKey(
        Quotation,
        related_name="items",
        on_delete=models.CASCADE
    )

    description = models.CharField(max_length=255)
    qty = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=14, decimal_places=2)

    @property
    def subtotal(self):
        return self.qty * self.price

class QuotationFile(models.Model):

    FILE_TYPE_CHOICES = [
        ("quotation", "Quotation PDF"),
        ("acc", "Accepted Quotation"),
        ("invoice", "Invoice"),
    ]

    quotation = models.ForeignKey(
        "Quotation",
        related_name="files",
        on_delete=models.CASCADE
    )

    file_url = models.URLField()
    file_id = models.CharField(max_length=255, blank=True, null=True)  # PDF
    doc_id = models.CharField(max_length=255, blank=True, null=True)   # Google Docs

    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES)

    file_name = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.quotation.quotation_no} - {self.file_type}"