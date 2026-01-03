from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.package.models import PackageFreelancerInvitation
from apps.notifications.services import create_notification


@receiver(post_save, sender=PackageFreelancerInvitation)
def send_freelancer_invitation_notification(sender, instance, created, **kwargs):
    """
    Freelancer-ə paket dəvəti göndərildikdə bildiriş yarat
    """
    if created and instance.status == 'pending':
        # Bildiriş yarat
        create_notification(
            recipient=instance.freelancer,
            notification_type_code='package_invitation',
            title=f'Yeni Paket Dəvəti: {instance.package.name}',
            message=instance.message or f'Siz "{instance.package.name}" paketinə dəvət olunmusunuz.',
            sender=instance.invited_by,
            content_object=instance,
            url=f'/freelancer/invitations/{instance.id}/',
            notification_status='pending'
        )


@receiver(post_save, sender=PackageFreelancerInvitation)
def update_package_status(sender, instance, **kwargs):
    """
    Freelancer dəvətə cavab verdikdə paket statusunu yenilə
    """
    if instance.status in ['accepted', 'declined']:
        package = instance.package
        
        # Bütün dəvətləri yoxla
        total_invitations = package.freelancer_invitations.count()
        accepted_invitations = package.freelancer_invitations.filter(status='accepted').count()
        
        # Əgər hamısı qəbul edibsə, statusu dəyiş
        if total_invitations > 0 and accepted_invitations == total_invitations:
            package.status = 'ready_for_sale'
            package.save(update_fields=['status'])
            
            # Paket yaradana bildiriş göndər
            if package.requests.exists():
                request_obj = package.requests.first()
                if request_obj.user:
                    create_notification(
                        recipient=request_obj.user,
                        notification_type_code='package_ready',
                        title=f'Paket Hazırdır: {package.name}',
                        message=f'"{package.name}" paketi üçün bütün freelancer-lər qəbul etdi. Paket satışa hazırdır.',
                        content_object=package,
                        url=f'/packages/{package.slug}/',
                        notification_status='completed'
                    )
