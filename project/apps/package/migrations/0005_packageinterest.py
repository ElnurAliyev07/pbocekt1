# Generated manually

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('package', '0004_remove_package_package_slug_idx_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='PackageInterest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('package_name', models.CharField(max_length=255, verbose_name='Paket adı')),
                ('name', models.CharField(max_length=100, verbose_name='İstifadəçi adı')),
                ('email', models.EmailField(max_length=254, verbose_name='Email')),
                ('phone', models.CharField(max_length=20, verbose_name='Telefon')),
                ('message', models.TextField(blank=True, null=True, verbose_name='Mesaj')),
                ('status', models.CharField(choices=[('new', 'Yeni'), ('contacted', 'Əlaqə saxlanılıb'), ('completed', 'Tamamlanıb')], default='new', max_length=20, verbose_name='Status')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Yaradılma tarixi')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Yenilənmə tarixi')),
                ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='package_interests', to=settings.AUTH_USER_MODEL, verbose_name='İstifadəçi')),
            ],
            options={
                'verbose_name': 'Paket Marağı',
                'verbose_name_plural': 'Paket Maraqları',
                'ordering': ['-created_at'],
                'indexes': [
                    models.Index(fields=['-created_at'], name='package_pac_created_idx'),
                    models.Index(fields=['status'], name='package_pac_status_idx'),
                    models.Index(fields=['email'], name='package_pac_email_idx'),
                ],
            },
        ),
    ]
