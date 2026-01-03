from django.conf import settings


# def get_media_url(request, file):
#     if file:
#         full_url = request.build_absolute_uri(file.url)
#         return full_url
#     else:
#         return "Dosya mevcut değil."
    
def get_media_url(file):
    if file:
        return f"{settings.SITE_URL}{settings.MEDIA_URL}{file.name}"
    return "Dosya mevcut değil."