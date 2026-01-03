# Generated manually for package search optimization

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('package', '0002_alter_package_cover_image'),
    ]

    operations = [
        migrations.AddIndex(
            model_name='package',
            index=models.Index(fields=['slug'], name='package_slug_idx'),
        ),
        migrations.AddIndex(
            model_name='package',
            index=models.Index(fields=['name'], name='package_name_idx'),
        ),
        migrations.AddIndex(
            model_name='package',
            index=models.Index(fields=['price'], name='package_price_idx'),
        ),
        migrations.AddIndex(
            model_name='package',
            index=models.Index(fields=['period'], name='package_period_idx'),
        ),
    ]
