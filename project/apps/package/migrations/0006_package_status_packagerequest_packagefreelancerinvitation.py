# Generated manually

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('package', '0005_packageinterest'),
    ]

    operations = [
        # Add status field to Package
        migrations.AddField(
            model_name='package',
            name='status',
            field=models.CharField(
                choices=[
                    ('draft', 'Qaralama'),
                    ('pending_freelancers', 'Freelancer gözləyir'),
                    ('ready_for_sale', 'Satışa hazır'),
                    ('active', 'Aktiv'),
                    ('inactive', 'Deaktiv')
                ],
                default='draft',
                max_length=30,
                verbose_name='Status'
            ),
        ),
        
        # Create PackageRequest model
        migrations.CreateModel(
            name='PackageRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('package_name', models.CharField(max_length=255, verbose_name='Paket adı')),
                ('description', models.TextField(verbose_name='Təsvir')),
                ('price', models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Qiymət')),
                ('period', models.IntegerField(verbose_name='Müddət (gün)')),
                ('contact_name', models.CharField(max_length=100, verbose_name='Ad')),
                ('contact_email', models.EmailField(max_length=254, verbose_name='Email')),
                ('contact_phone', models.CharField(max_length=20, verbose_name='Telefon')),
                ('additional_notes', models.TextField(blank=True, null=True, verbose_name='Əlavə qeydlər')),
                ('status', models.CharField(
                    choices=[('pending', 'Gözləmədə'), ('approved', 'Təsdiqlənib'), ('rejected', 'Rədd edilib')],
                    default='pending',
                    max_length=20,
                    verbose_name='Status'
                )),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Yaradılma tarixi')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Yenilənmə tarixi')),
                ('approved_package', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='requests',
                    to='package.package',
                    verbose_name='Təsdiqlənmiş paket'
                )),
                ('user', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='package_requests',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='İstifadəçi'
                )),
            ],
            options={
                'verbose_name': 'Paket Müraciəti',
                'verbose_name_plural': 'Paket Müraciətləri',
                'ordering': ['-created_at'],
                'indexes': [
                    models.Index(fields=['-created_at'], name='package_req_created_idx'),
                    models.Index(fields=['status'], name='package_req_status_idx'),
                ],
            },
        ),
        
        # Create PackageFreelancerInvitation model
        migrations.CreateModel(
            name='PackageFreelancerInvitation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(
                    choices=[('pending', 'Gözləmədə'), ('accepted', 'Qəbul edilib'), ('declined', 'Rədd edilib')],
                    default='pending',
                    max_length=20,
                    verbose_name='Status'
                )),
                ('message', models.TextField(blank=True, null=True, verbose_name='Dəvət mesajı')),
                ('response_message', models.TextField(
                    blank=True,
                    help_text='Freelancer-in cavabı',
                    null=True,
                    verbose_name='Cavab mesajı'
                )),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Dəvət tarixi')),
                ('responded_at', models.DateTimeField(blank=True, null=True, verbose_name='Cavab tarixi')),
                ('freelancer', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='package_invitations',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Freelancer'
                )),
                ('invited_by', models.ForeignKey(
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='sent_invitations',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Dəvət edən'
                )),
                ('package', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='freelancer_invitations',
                    to='package.package',
                    verbose_name='Paket'
                )),
            ],
            options={
                'verbose_name': 'Freelancer Dəvəti',
                'verbose_name_plural': 'Freelancer Dəvətləri',
                'ordering': ['-created_at'],
                'indexes': [
                    models.Index(fields=['-created_at'], name='package_inv_created_idx'),
                    models.Index(fields=['status'], name='package_inv_status_idx'),
                    models.Index(fields=['freelancer', 'status'], name='package_inv_freelancer_status_idx'),
                ],
            },
        ),
        migrations.AlterUniqueTogether(
            name='packagefreelancerinvitation',
            unique_together={('package', 'freelancer')},
        ),
    ]
