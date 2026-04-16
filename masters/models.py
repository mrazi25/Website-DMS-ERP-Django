from django.db import models

# Create your models here.
class Company(models.Model):
    name = models.CharField(max_length=255)
    acronym = models.CharField(max_length=10, blank=True)
    code = models.CharField(max_length=10, unique=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class BankAccount(models.Model):
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="bank_accounts"
    )
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=100)
    account_holder = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.bank_name} - {self.account_number}"


class InternalPIC(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    position = models.CharField(max_length=100, blank=True)

    signature_image = models.ImageField(
        upload_to="signatures/",
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name
