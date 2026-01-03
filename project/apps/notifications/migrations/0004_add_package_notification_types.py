# Generated manually

from django.db import migrations


def add_package_notification_types(apps, schema_editor):
    """Add package-related notification types"""
    NotificationType = apps.get_model('notifications', 'NotificationType')
    
    # Create notification types if they don't exist
    NotificationType.objects.get_or_create(
        code='package_invitation',
        defaults={'description': 'Paketə dəvət'}
    )
    NotificationType.objects.get_or_create(
        code='package_ready',
        defaults={'description': 'Paket satışa hazırdır'}
    )


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0003_alter_notification_notification_status'),
    ]

    operations = [
        migrations.RunPython(add_package_notification_types),
    ]
