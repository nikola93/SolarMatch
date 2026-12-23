from django.conf import settings
from django.db import models


class Homeowner(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="homeowner")

    def __str__(self) -> str:
        return str(self.user)
