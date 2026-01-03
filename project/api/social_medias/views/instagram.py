from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status

from django.utils.timezone import now

from drf_spectacular.utils import extend_schema

from apps.social_medias.models import InstagramAccount
from apps.social_medias.tasks.instagram import fetch_and_store_instagram_user_task, delayed_publish_task

from apps.reserve.models.post import PlatformSpecificSchedule, PostMedia


from celery.result import AsyncResult
import time


from utils.api_client.exceptions import APIError
from utils.analyzers.check_media_type import check_media_type_by_extension
from utils.upload.media_url import get_media_url

from apps.social_medias.services.instagram import InstagramService
from ..serializers.instagram import InstagramAccountSerializer, InstagramMediaPublishSerializer


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
    OpenApiExample,
    inline_serializer,
)
from rest_framework import serializers
import requests
from django.conf import settings
from apps.social_medias.models import SocialAccount
import logging

from apps.social_medias.services.instagram import InstagramService

logger = logging.getLogger(__name__)

@extend_schema(
    tags=["Social Media"],
    summary="Instagram OAuth Callback",
    description="Instagram ile giriş sonrası alınan `code` ile kullanıcının seçtiği Instagram hesaplarını getirir.",
    request=inline_serializer(
        name="InstagramCallbackRequest",
        fields={
            "code": serializers.CharField(help_text="Instagram tarafından redirect sonrası dönen code"),
        },
    ),
    responses={
        200: inline_serializer(
            name="InstagramCallbackResponse",
            fields={
                "message": serializers.CharField(),
                "instagram_accounts": serializers.ListField(),
            },
        ),
        400: inline_serializer(
            name="InstagramCallbackError",
            fields={
                "error": serializers.CharField(),
                "details": serializers.DictField(required=False),
            },
        ),
    },
    examples=[
        OpenApiExample(
            name="Başarılı Response",
            value={
                "message": "Instagram hesapları başarıyla alındı",
                "instagram_accounts": [
                    {
                        "id": "987654321",
                        "username": "business1",
                        "name": "Business Account 1",
                        "profile_picture_url": "https://example.com/profile.jpg",
                        "followers_count": 1000,
                        "media_count": 50,
                        "biography": "Business account description",
                        "business_account_id": "123456789",
                        "access_token": "EAA..."

                    },
                    {
                        "id": "987654322",
                        "username": "business2",
                        "name": "Business Account 2",
                        "profile_picture_url": "https://example.com/profile2.jpg",
                        "followers_count": 2000,
                        "media_count": 100,
                        "biography": "Another business account",
                        "business_account_id": "123456790",
                        "access_token": "EAA..."
                    }
                ]
            },
            response_only=True
        ),
        OpenApiExample(
            name="Hata Response - Code Eksik",
            value={
                "error": "Code parametresi gerekli",
                "details": {
                    "required_fields": ["code"],
                    "received_data": {}
                }
            },
            response_only=True,
            status_codes=['400']
        ),
        OpenApiExample(
            name="Hata Response - Instagram Hesabı Bulunamadı",
            value={
                "error": "Instagram business hesabı bulunamadı",
                "details": {
                    "reason": "Seçilen sayfalarda Instagram business hesabı bulunmuyor",
                    "selected_pages": ["Page 1", "Page 2"]
                }
            },
            response_only=True,
            status_codes=['400']
        ),
        OpenApiExample(
            name="Hata Response - API Hatası",
            value={
                "error": "Instagram API ile iletişim hatası",
                "details": {
                    "error_code": "190",
                    "error_message": "Invalid OAuth access token"
                }
            },
            response_only=True,
            status_codes=['500']
        )
    ]
)
class InstagramCallbackView(APIView):
    instagram_service = InstagramService()

    def post(self, request):
        try:
            code = request.data.get("code")
            if not code:
                return Response(
                    {"error": "Code parametresi gerekli"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token_data = self.instagram_service.get_access_token(code)
            access_token = token_data.get("access_token")
            self.instagram_service.set_access_token(access_token=access_token)
            
            if not access_token:
                return Response(
                    {"error": "Access token alınamadı"},
                    status=status.HTTP_400_BAD_REQUEST
                )
         
            accounts_reponse = self.instagram_service.get_accounts()

            pages_data = []

            for account in accounts_reponse.get("data", []):
                ig_response = self.instagram_service.get_instagram_businnes_account(account.get("id"), account.get("access_token"))
                
                if ig_response.get("instagram_business_account"):

                    ig_account_response = self.instagram_service.get_instagram_business_account_details(ig_response.get("instagram_business_account")["id"], account.get("access_token"))

                    ig_account_response['access_token'] = account.get("access_token")
                    ig_account_response['businness_account_id'] = account.get("id")
                    pages_data.append(ig_account_response)
              

            return Response({
                "message": "Instagram business accounts retrieved successfully",
                "instagram_accounts": pages_data
            }, status=status.HTTP_200_OK)

        except requests.RequestException as e:
            logger.error(f"Facebook API request error: {str(e)}")
            return Response(
                {"error": "Facebook API ile iletişim hatası", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            logger.error(f"Unexpected error in Facebook callback: {str(e)}")
            return Response(
                {"error": "Beklenmeyen bir hata oluştu", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@extend_schema(tags=['Instagram'])
class InstagramAccountsListView(generics.GenericAPIView):
    """
    Instagram hesaplarını listelemek için generic view.
    """
    serializer_class = InstagramAccountSerializer
    
    def get_queryset(self):
        # Instagram servisini çağırıp gelen veriyi döndürüyoruz
        instagram_service = InstagramService()
        try:
            accounts_response = instagram_service.get_accounts()
            for account in accounts_response.get("data", []):
                print("******************")
                print("User")
                print(account["id"])
                businnes_response = instagram_service.get_instagram_businnes_account(account["id"])
                print("Businnes accunnt")
                businnes_response_data = businnes_response.get("instagram_business_account")
                if businnes_response_data:
                    print(businnes_response_data["id"])
                    print("Instagram accunnt")
                    instagram_user_response = instagram_service.get_instagram_user(businnes_response_data["id"])
                    print(instagram_user_response)
                    # media_objects_response = instagram_service.get_instagram_media_objects(businnes_response_data["id"])
                    # print("Media objects")
                    # for media_object in media_objects_response.get("data", []):
                    #     print(media_object)

            return accounts_response.get("data", [])  # "data" altındaki listeyi alıyoruz.
        except APIError as e:
            return []  # Hata durumunda boş liste döndürüyoruz

    def get(self, request):
        queryset = self.get_queryset()  # Verileri alıyoruz
        # serializer = self.get_serializer(queryset, many=True)  # Veriyi serialize ediyoruz
        # return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"salam"}, status=status.HTTP_200_OK)


@extend_schema(tags=['Instagram'])
class InstagramAccountDetailView(generics.GenericAPIView):
    """
    Belirli bir Instagram hesabını username'e göre döndüren detay görünümü.
    """
    serializer_class = InstagramAccountSerializer

    def get(self, request, username):
        # Celery görevi başlatılıyor
        task = fetch_and_store_instagram_user_task.delay(username)
        
        # Görevin tamamlanmasını bekle
        timeout = 40  # Maksimum bekleme süresi (saniye)
        poll_interval = 1  # Sorgu aralığı (saniye)
        elapsed_time = 0

        while not task.ready() and elapsed_time < timeout:
            time.sleep(poll_interval)
            elapsed_time += poll_interval

        # Görev tamamlanmadıysa zaman aşımı hatası döndür
        if not task.ready():
            return Response(
                {"detail": "Görev zaman aşımına uğradı."},
                status=status.HTTP_504_GATEWAY_TIMEOUT,
            )

        # Görev sonucu alınıyor
        account = task.result

        if not account:
            # Eğer hesap bulunamazsa 404 döndür
            return Response(
                {"detail": "Instagram hesabı bulunamadı."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Hesap bulunursa serialize ederek döndür
        serializer = self.get_serializer(account)
        return Response({
            f"{username} is found"
        }, status=status.HTTP_200_OK)


@extend_schema(tags=['Instagram'])
class InstagramAccountMediaDetailView(generics.GenericAPIView):
    """
    Belirli bir Instagram hesabını username'e göre döndüren detay görünümü.
    """
    serializer_class = InstagramAccountSerializer
    instagram_service = InstagramService()

    def get(self, request, username):
        instagram_account = InstagramAccount.objects.get(username = username)
        if instagram_account:
            instrgam_media_objects_response = self.instagram_service.get_instagram_media_objects(instagram_account.instagram_id)
            for media_object in instrgam_media_objects_response.get("data", []):
                instagram_media_response = self.instagram_service.get_instagram_media(media_object["id"])
                print(instagram_media_response)

        return Response({
            f"{username} is found"
        }, status=status.HTTP_200_OK)

@extend_schema(
    tags=["Instagram"]
)
class InstagramAccountMediaPublishView(generics.GenericAPIView):
    """
    Belirli bir Instagram hesabını username'e göre döndüren detay görünümü.
    """
    instagram_service = InstagramService()
    serializer_class = InstagramMediaPublishSerializer


    def post(self, request, username):
        instagram_account = InstagramAccount.objects.get(username = username)
        if instagram_account:
            data = request.data
            if data["media_type"] == "post":
                if len(data["medias"]) == 0:
                    return Response({"detail": "You must upload at least one image"}, status=status.HTTP_400_BAD_REQUEST)
                if len(data["medias"]) > 1:
                    return Response({"detail": "You can't upload more than one image"}, status=status.HTTP_400_BAD_REQUEST)
                media_response = self.instagram_service.post_instagram_single_post_media(instagram_account.instagram_id, data["medias"][0], data.get("caption", None))
                publish_response = self.instagram_service.post_instagram_publish_container(instagram_account.instagram_id, media_response["id"])
                print(publish_response)
            elif data["media_type"] == "reels":
                if len(data["medias"]) == 0:
                    return Response({"detail": "You must upload at least one video"}, status=status.HTTP_400_BAD_REQUEST)
                if len(data["medias"]) > 1:
                    return Response({"detail": "You can't upload more than one video"}, status=status.HTTP_400_BAD_REQUEST)
                media_response = self.instagram_service.post_instagram_reels_media(instagram_account.instagram_id, data["medias"][0], data.get("caption", None), data.get("cover_url", None), data.get("thumb_offset", None))
               
                task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                
                # Task-in icrasını gözləyirik
                try:
                    result = task.get(timeout=55)
                    print(f"Task başarıyla tamamlandı: {result}")
                    return Response({"detail": "Reels published successfully", "result": result}, status=status.HTTP_200_OK)
                except Exception as e:
                    print(f"Task sırasında hata oluştu: {str(e)}")
                    return Response({"detail": f"Task failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            elif data["media_type"] == "story":
                if len(data["medias"]) == 0:
                    return Response({"detail": "You must upload at least one image"}, status=status.HTTP_400_BAD_REQUEST)
                if len(data["medias"]) > 1:
                    return Response({"detail": "You can't upload more than one image"}, status=status.HTTP_400_BAD_REQUEST)
                media_response = self.instagram_service.post_instagram_story_media(instagram_account.instagram_id, data["medias"][0])
                task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                
                # Task-in icrasını gözləyirik
                try:
                    result = task.get(timeout=55)
                    print(f"Task başarıyla tamamlandı: {result}")
                    return Response({"detail": "Reels published successfully", "result": result}, status=status.HTTP_200_OK)
                except Exception as e:
                    print(f"Task sırasında hata oluştu: {str(e)}")
                    return Response({"detail": f"Task failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

            elif data["media_type"] == "carousel":
                if len(data["medias"]) == 0:
                    return Response({"detail": "You must upload at least one image"}, status=status.HTTP_400_BAD_REQUEST)
                if len(data["medias"]) > 10:
                    return Response({"detail": "You can't upload more than 10 images"}, status=status.HTTP_400_BAD_REQUEST)
                media_response = self.instagram_service.post_instagram_carousel_media(instagram_account.instagram_id, data["medias"], data.get("caption", None))
                task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                
                # Task-in icrasını gözləyirik
                try:
                    result = task.get(timeout=60)
                    print(f"Task;baseşarıyla tamamlandı: {result}")
                    return Response({"detail": "Reels published successfully", "result": result}, status=status.HTTP_200_OK)
                except Exception as e:
                    print(f"Task sırasında hata oluştu: {str(e)}")
                    return Response({"detail": f"Task failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            f"{username} is found"
        }, status=status.HTTP_200_OK)
    


# @extend_schema(tags=['Instagram'])
# class InstagramTestApi(generics.GenericAPIView):
#     def get(self, request):
#         scheduled_posts = PlatformSpecificSchedule.objects.filter(
#             scheduled_date__lte=now(),
#             status='scheduled'
#         )
#         instagram_service = InstagramService()

#         for post in scheduled_posts:
#             planning = post.post.planning_post.planning
#             post_medias = PostMedia.objects.filter(post = post.post)
#             # platform = PlanningPlatform.objects.filter(planning = planning, title = post.platform.name).first()
 
#             if platform.title == "instagram":   
#                 username = platform.link.split("/")[3]
              
#                 instagram_account = InstagramAccount.objects.get(username = username)
#                 if instagram_account:
#                     if post.content_type == "post":
#                         if post_medias.count() == 1:
#                             media_response = instagram_service.post_instagram_single_post_media(instagram_account.instagram_id, get_media_url(post_medias[0].file), post.post.content)
#                             publish_response = instagram_service.post_instagram_publish_container(instagram_account.instagram_id, media_response["id"])
#                             # instagram_service.post_instagram_single_post_media(instagram_account.instagram_id, post_medias[0].file.url)
#                     elif post.content_type == "reels":
#                         if post_medias.count() == 1:
#                             media_response = instagram_service.post_instagram_reels_media(instagram_account.instagram_id,get_media_url(post_medias[0].file), post.post.content)
#                             task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
#                     elif post.content_type == "story":
#                         if post_medias.count() == 1:
#                             media_response = instagram_service.post_instagram_story_media(instagram_account.instagram_id, get_media_url(post_medias[0].file))
#                             task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                     
#                     elif post.content_type == "carousel":
#                         if post_medias.count() > 1 and post_medias.count() <= 10:
#                             media_urls = []
#                             for media in post_medias:
#                                 media_urls.append(get_media_url(media.file))
#                             media_response = instagram_service.post_instagram_carousel_media(instagram_account.instagram_id, media_urls, post.post.content)
#                             task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                    
                
#             # Burada yayınlama işlemini gerçekleştirebilirsin
#             # post.status = 'published'
#             post.published_date = now()
#             post.save()

#         return Response({"salam"}, status=status.HTTP_200_OK)