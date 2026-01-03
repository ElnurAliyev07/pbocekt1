from django.contrib.contenttypes.models import ContentType

from apps.documents.models import File 

class FileHandlerMixin:
    def handle_file(self, instance, file):
        if file:
            content_type = ContentType.objects.get_for_model(instance.__class__)
            File.objects.create(
                content_type=content_type,
                object_id=instance.id,
                file=file
            )
