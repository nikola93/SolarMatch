from django.db import models


class ProjectStatus(models.TextChoices):
    OPEN = "open"
    CLOSED = "closed"
