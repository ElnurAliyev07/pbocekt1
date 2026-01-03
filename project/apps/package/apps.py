from django.apps import AppConfig

class PackageConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.package'
    
    def ready(self):
        import apps.package.signals  # Signal-ları import et
