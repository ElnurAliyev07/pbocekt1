from django.db import models
from django.utils.translation import gettext_lazy as _


class MembershipStatus(models.TextChoices):
    Member = 'member', _('Üzv') 
    Moderator = 'moderator', _('Moderator')  
    Admin = 'admin', _('Admin')  
        
   