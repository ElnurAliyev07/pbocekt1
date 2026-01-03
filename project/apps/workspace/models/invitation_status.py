from django.db import models
from django.utils.translation import gettext_lazy as _

class InvitationStatus(models.TextChoices):
    PENDING = "pending", _("Gözləmədə")
    ACCEPTED = "accepted", _("Qəbul edildi")
    REJECTED = "rejected", _("Rədd edildi")
