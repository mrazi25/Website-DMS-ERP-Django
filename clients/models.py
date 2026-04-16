from django.db import models

# Create your models here.

class Client(models.Model):
    name = models.CharField(max_length=150)
    pic = models.CharField(max_length=150, blank=True)
    email = models.EmailField()
    company = models.CharField(max_length=150, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
