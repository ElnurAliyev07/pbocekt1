from celery import shared_task
import time
from celery.exceptions import SoftTimeLimitExceeded

from apps.social_medias.models import InstagramAccount
from ..services.instagram import InstagramService

@shared_task
def fetch_and_store_instagram_user_task(username):
    """
    Instagram kullanıcı bilgilerini API'den al ve veritabanına kaydet.
    """
    instagram_service = InstagramService()
    accounts_response = instagram_service.get_accounts()
    accounts = accounts_response.get("data", [])

    for acc in accounts:
        businnes_response = instagram_service.get_instagram_businnes_account(acc["id"])
        if "instagram_business_account" in businnes_response and businnes_response["instagram_business_account"]:
            businnes_response_data = businnes_response.get("instagram_business_account")
            instagram_user_response = instagram_service.get_instagram_user(businnes_response_data["id"])
            if username == instagram_user_response['username']:
                account, created = InstagramAccount.objects.get_or_create(
                    username=instagram_user_response['username'],
                    defaults={
                        "instagram_id": businnes_response_data["id"],
                        "page_id": acc["id"],
                    }
                )
                return account
    return None



@shared_task(bind=True)
def delayed_publish_task(self, instagram_id, media_id):
    """
    30 saniye bekleyerek bir işlem yapan örnek görev.
    """
    instagram_service = InstagramService()

    try:
        # Görev başlıyor
        print(f"Başlıyor: Media ID: {media_id}, Instagram ID: {instagram_id}")
        
        # İşlemi doğrudan başlatmak yerine Celery'nin delay mekanizmasını kullanabilirsiniz.
        time.sleep(35)  # Test ortamında kullanabilirsiniz, prod'da kaldırılabilir
        
        # İşlem yap
        publish_response = instagram_service.post_instagram_publish_container(instagram_id, media_id)
        print(publish_response)

        # İşlem tamamlandı
        print(f"İşlem tamamlandı: Media ID: {media_id}, Instagram ID: {instagram_id}")
        return {"status": "success", "detail": publish_response}
    
    except SoftTimeLimitExceeded:
        print(f"Görev zaman aşımına uğradı: Media ID: {media_id}")
        return {"status": "failed", "detail": "Task timeout"}