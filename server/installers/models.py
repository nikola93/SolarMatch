from django.conf import settings
from django.db import models


class Installer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="installer")
    company_name = models.CharField(max_length=200)

    def __str__(self) -> str:
        return self.company_name
