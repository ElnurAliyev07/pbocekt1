
# from celery import shared_task
# from django.utils.timezone import now

# from apps.social_medias.models import InstagramAccount
# from apps.reserve.models.post import PlatformSpecificSchedule, PostMedia
# from apps.workspace.models import PlanningPlatform

# from ..models import PlatformSpecificSchedule

# from api.social_platforms.services.instagram import InstagramService
# from utils.upload.media_url import get_media_url

# from apps.social_medias.tasks.instagram import delayed_publish_task

# @shared_task
# def publish_scheduled_posts():
#     """
#     Checks and publishes posts that are scheduled at or before the current time.
#     """
#     scheduled_posts = PlatformSpecificSchedule.objects.filter(
#             scheduled_date__lte=now(),
#             status='scheduled'
#         )
#     instagram_service = InstagramService()

#     for post in scheduled_posts:
#         planning = post.post.planning_post.planning
#         post_medias = PostMedia.objects.filter(post = post.post)
#         platform = PlanningPlatform.objects.filter(planning = planning, title = post.platform.name).first()
 
#         if platform.title == "instagram":   
#             username = platform.link.split("/")[3]
              
#             instagram_account = InstagramAccount.objects.get(username = username)
#             if instagram_account:
#                 if post.content_type == "post":
#                     if post_medias.count() == 1:
#                         media_response = instagram_service.post_instagram_single_post_media(instagram_account.instagram_id, get_media_url(post_medias[0].file), post.post.content)
#                         publish_response = instagram_service.post_instagram_publish_container(instagram_account.instagram_id, media_response["id"])
#                             # instagram_service.post_instagram_single_post_media(instagram_account.instagram_id, post_medias[0].file.url)
#                 elif post.content_type == "reels":
#                     if post_medias.count() == 1:
#                         media_response = instagram_service.post_instagram_reels_media(instagram_account.instagram_id,get_media_url(post_medias[0].file), post.post.content)
#                         task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
#                 elif post.content_type == "story":
#                     if post_medias.count() == 1:
#                         media_response = instagram_service.post_instagram_story_media(instagram_account.instagram_id, get_media_url(post_medias[0].file))
#                         task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                     
#                 elif post.content_type == "carousel":
#                     if post_medias.count() > 1 and post_medias.count() <= 10:
#                         media_urls = []
#                         for media in post_medias:
#                             media_urls.append(get_media_url(media.file))
#                         media_response = instagram_service.post_instagram_carousel_media(instagram_account.instagram_id, media_urls, post.post.content)
#                         task = delayed_publish_task.delay(instagram_account.instagram_id, media_response["id"])
                    
                
#             # Burada yayınlama işlemini gerçekleştirebilirsin
#         post.status = 'published'
#         post.published_date = now()
#         post.save()

#     return f"{scheduled_posts.count()} posts published."