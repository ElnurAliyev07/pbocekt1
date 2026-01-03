from utils.api_client.client import APIClient
from utils.api_client.exceptions import APIError
from utils.analyzers.check_media_type import check_media_type_by_extension

from django.conf import settings

import time

class InstagramService:
    def __init__(self, base_url: str = "https://graph.facebook.com/v23.0"):
        """
        Post işlemleri için servis sınıfı.
        
        :param base_url: API'nin temel URL'si.
        """
        self.api_client = APIClient(base_url)
        self.access_token = ""  
        
    def set_access_token(self, access_token):
        self.access_token  = access_token

    def get_access_token(self, code):
        params = {
            "client_id": settings.INSTAGRAM_APP_ID,
            "client_secret": settings.INSTAGRAM_APP_SECRET,
            "redirect_uri": settings.INSTAGRAM_REDIRECT_URI,
            "code": code,
        }
        try:
            return self.api_client.get(f"/oauth/access_token", params=params)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []

    def get_me(self):
        params = {
            "fields": "id,name,email,picture,gender,locale,timezone",
            "access_token": self.access_token,
        }
        try:
            return self.api_client.get(f"/me", params=params)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []

    def get_accounts(self):
        params = {
            "limit": 10000,
            "access_token": self.access_token,
        }
        try:
            return self.api_client.get(f"/me/accounts", params=params)
        except APIError as e:
            return e
        
    
    def get_instagram_businnes_account(self, pageID, access_token):
        params = {
            "access_token": access_token,
            "fields": "instagram_business_account"
        }
        try:
            return self.api_client.get(f"/{pageID}", params=params)
        except APIError as e:
            return e
        
    def get_instagram_business_account_details(self, ig_id, access_token):
        """
        Verilen bir Facebook Page ID için ilişkili Instagram Business hesabının detaylarını alır.
        """
        try:
            # Şimdi Instagram Business hesabının detaylarını al
            insta_fields = [
                "username",
                "name",
                "profile_picture_url",
                "biography",
                "followers_count",
                "follows_count",
                "media_count",
            ]
            insta_params = {
                "access_token": access_token,
                "fields": ",".join(insta_fields)
            }
            insta_response = self.api_client.get(f"/{ig_id}", params=insta_params)
            return insta_response

        except APIError as e:
            return {"error": str(e)}

        
    def get_instagram_media_objects(self, igUserID):
        params = {
            "access_token": self.access_token,
        }
        try:
            return self.api_client.get(f"/{igUserID}/media", params=params)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []
        

    def get_instagram_media(self, igMediaID):
        params = {
            "access_token": self.access_token,
            "fields": "id,media_type,media_url,owner,timestamp"
        }
        try:
            return self.api_client.get(f"/{igMediaID}", params=params)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []

    def get_instagram_user(self, igUserID):
        params = {
            "access_token": self.access_token,
            "fields": "username"
        }
        # api_client = APIClient("https://graph.facebook.com/v22.0")
        try:
            return self.api_client.get(f"/{igUserID}", params=params)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []
        

    def post_instagram_single_post_media(self, igUserID, media_url, caption = None, is_carousel_item = False):
        print("single -----------------")

        data = {
            "access_token": self.access_token,
        }
        media_type = check_media_type_by_extension(media_url)
        if media_type == 'image':
            data["image_url"] = media_url
        elif media_type == 'video':
            data["video_url"] = media_url
            data["media_type"] = "VIDEO"

        if caption:
            data["caption"] = caption
        if is_carousel_item:
            data["is_carousel_item"] = "true"
        print(data)

        try:
            return self.api_client.post(f"/{igUserID}/media", data=data)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []
        
    def post_instagram_carousel_media(self, igUserID, medias_urls, caption = None):
        data = {
            "access_token": self.access_token,
            "media_type": "CAROUSEL"
        }
        creation_ids = ""
        print("------------------")
        print(medias_urls)
        for index, url in enumerate(medias_urls):
            media_response = self.post_instagram_single_post_media(igUserID, url, None, True)
            creation_ids += f"{media_response['id']}"
            if index != len(medias_urls) - 1:
                creation_ids += ","


        if caption:
            data["caption"] = caption
        data["children"] = creation_ids
        print(data)
        time.sleep(30)
        try:
            return self.api_client.post(f"/{igUserID}/media", data=data)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []
        
    
    def post_instagram_story_media(self, igUserID, media_url):
        data = {
            "access_token": self.access_token,
            "media_type": "STORIES"
        }
        media_type = check_media_type_by_extension(media_url)
        if media_type == 'image':
            data["image_url"] = media_url
        elif media_type == 'video':
            data["video_url"] = media_url
        print(data)
        try:
            return self.api_client.post(f"/{igUserID}/media", data=data)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []

    def post_instagram_reels_media(self, igUserID, media_url, caption = None, cover_url = None, thumb_offset = None):
        data = {
            "access_token": self.access_token,
            "video_url": media_url,
            "media_type": "REELS",
        }
        if caption:
            data["caption"] = caption
        if cover_url:
            data["cover_url"] = cover_url
        if thumb_offset:
            data["thumb_offset"] = thumb_offset
            
        try:
            return self.api_client.post(f"/{igUserID}/media", data=data)
        except APIError as e:
            print(f"Hata oluştu: {e}")
            return []
    
    def post_instagram_publish_container(self, igUserID, creationId):
        data = {
            "creation_id": int(creationId),
            "access_token": self.access_token,
        }
        print(data)
        try:
            return self.api_client.post(f"/{igUserID}/media_publish", data=data)
        except APIError as e: 
            print(f"Hata olştu: {e}")
            return []