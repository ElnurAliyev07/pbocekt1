from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.workspace.models import PlanningPost
from apps.workspace.models import Task # Assuming Task is correctly imported

from apps.social_medias.models import SocialMediaPlatform

from utils.constants.choices import (
    PLATFORM_CONTENT_TYPES,
    PLATFORM_CONTENT_TYPES_ALL,
)

User = get_user_model()


class Hashtag(models.Model):
    """
    Represents a hashtag that can be associated with posts.
    """
    name = models.CharField(max_length=100, unique=True, help_text="The hashtag text (e.g., #django).")

    def __str__(self):
        return self.name


class MentionedUser(models.Model):
    """
    Represents a user mentioned in a post.
    """
    username = models.CharField(max_length=150, help_text="Username of the mentioned user (e.g., @username).")
    platform_user_id = models.CharField(max_length=255, null=True, blank=True, help_text="Platform-specific ID of the mentioned user, if available.")
    # Consider adding a ForeignKey to SocialMediaPlatform if mentions are platform-specific

    def __str__(self):
        return self.username


class Post(models.Model):
    """
    Represents a generic social media post, which may be scheduled across multiple platforms.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',
        blank = True,
        null=True, # Kept null=True as per original, consider if it should be mandatory
        help_text="User who created this post."
    )
    planning_post = models.OneToOneField(
        PlanningPost,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reserved_post',
        help_text="Planning post that this post is based on."
    )
    task = models.OneToOneField(
        Task,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='post',
        help_text="Optional task associated with this post (e.g., in a campaign)."
    )
    content = models.TextField(null=True, blank=True, help_text="Default content for the post.")
    joint_post = models.BooleanField(default=False, help_text="Whether this post is a joint collaboration.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    scheduled_date = models.DateTimeField(help_text="Date and time the post  for publishing.", null = True, blank=True)
    published_date = models.DateTimeField(null=True, blank=True, help_text="Actual date and time the post was published.")
  

    # Fields for recurring posts
    is_recurring = models.BooleanField(default=False, help_text="Is this a recurring post?")
    recurrence_rule = models.TextField(null=True, blank=True, help_text="Recurrence rule (e.g., RRULE string for iCalendar).")
    recurrence_end_date = models.DateTimeField(null=True, blank=True, help_text="End date for the recurrence.")


    def __str__(self):
        return f"Post {self.pk} by {self.user.username if self.user else 'Unknown User'}"


class PlatformSpecificSchedule(models.Model):
    """
    Represents a platform-specific scheduled version of a post, with timing and format details.
    """
    PUBLISHED = 'published'
    CANCELLED = 'cancelled'
    FAILED_PERMANENTLY = 'failed_permanently'
    FAILED = 'failed'
    ARCHIVED = 'archived'
    DRAFT = 'draft'
    PENDING_APPROVAL = 'pending_approval'
    SCHEDULED = 'scheduled'
    PUBLISHING = 'publishing'

    
    STATUS_CHOICES = [
        (DRAFT, _('Tələb olunur')), # Draft / Required
        (PENDING_APPROVAL, _('Təsdiq Gözləyir')), # Pending Approval
        (SCHEDULED, _('Planlaşdırıldı')), # Scheduled
        (PUBLISHING, _('Yayınlanır')), # Publishing
        (PUBLISHED, _('Yayınlandı')), # Published
        (FAILED, _('Xətalı')), # Failed
        (ARCHIVED, _('Arxivlendi')), # Archived
    ]

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='platform_schedules')
    platform = models.CharField(
        max_length=20, 
        choices=SocialMediaPlatform.choices if hasattr(SocialMediaPlatform, 'choices') else [], # Ensure choices are available
        null=True # Consider if this should be mandatory
    )
    content_type = models.CharField(
        max_length=20, 
        choices=PLATFORM_CONTENT_TYPES_ALL,
        null=True,
        blank=True,
        help_text="Platform için uygun içerik türü (ör. Instagram Story, Facebook Post)"
    )
    content_override = models.TextField(null=True, blank=True, help_text="Platform-specific content, overrides Post.content if provided.")
    first_comment = models.TextField(null=True, blank=True, help_text="First comment for platforms like Instagram.")

    hashtags = models.ManyToManyField(Hashtag, blank=True, related_name="scheduled_posts", help_text="Hashtags for this specific scheduled post.")
    mentioned_users = models.ManyToManyField(MentionedUser, blank=True, related_name="mentioned_in_posts", help_text="Users mentioned in this specific scheduled post.")

    # New fields based on ContentData interface for platform-specific attributes
    title = models.CharField(max_length=255, null=True, blank=True, help_text="Title of the content (e.g., for YouTube Videos/Shorts, Facebook Videos).")
    description = models.TextField(null=True, blank=True, help_text="Description of the content (e.g., for YouTube Videos/Shorts, Facebook Videos).")
    tags_input = models.TextField(null=True, blank=True, help_text="Comma-separated tags (e.g., for YouTube Videos/Shorts).")
    category = models.CharField(max_length=100, null=True, blank=True, help_text="Category of the content (e.g., for YouTube Videos/Shorts).")
    music = models.CharField(max_length=255, null=True, blank=True, help_text="Music information (e.g., track ID, URL). Relevant for TikTok, Instagram Reels.")
    effects = models.CharField(max_length=255, null=True, blank=True, help_text="Effects used. Relevant for TikTok, Instagram Reels.")
    cover_image = models.FileField(upload_to='platform_schedule_media/', null=True, blank=True, help_text="Cover image. Relevant for Instagram Reels, TikTok.")
    thumbnail = models.FileField(upload_to='platform_schedule_media/', null=True, blank=True, help_text="Thumbnail image. Relevant for YouTube Videos/Shorts, Facebook Videos.")
    duration = models.PositiveIntegerField(null=True, blank=True, help_text="Duration in seconds. Relevant for video content.")
    aspect_ratio = models.CharField(max_length=20, null=True, blank=True, help_text="Aspect ratio (e.g., '9:16', '16:9'). Relevant for YouTube Shorts.")
    slides_count = models.PositiveIntegerField(null=True, blank=True, help_text="Number of slides. Relevant for Instagram Carousels, Facebook Carousels.")
    location = models.CharField(max_length=255, null=True, blank=True, help_text="Location tag for the post.")
    link = models.URLField(null=True, blank=True, help_text="Link to include in the post (e.g., for Instagram Stories, Facebook Posts).")

    scheduled_date = models.DateTimeField(help_text="Date and time the post is scheduled for publishing.", null = True, blank=True)
    published_date = models.DateTimeField(null=True, blank=True, help_text="Actual date and time the post was published.")
    status = models.CharField(
        max_length=20, # Increased length to accommodate new status 'pending_approval'
        choices=STATUS_CHOICES,
        default='draft',
        help_text="Publishing status of the scheduled post."
    )
    
    # Fields for retry mechanism
    retry_count = models.PositiveIntegerField(default=0, help_text="Number of times publishing has been retried.")
    last_retry_attempt_at = models.DateTimeField(null=True, blank=True, help_text="Timestamp of the last retry attempt.")
    error_message = models.TextField(null=True, blank=True, help_text="Error message if publishing failed.")
    
    publishing_task_id = models.CharField(max_length=255, null=True, blank=True, help_text="ID of the background task handling the publishing of this post.")


    def clean(self):
        """
        Validate that the selected content_type is valid for the selected platform.
        """
        super().clean() 
        if self.platform and self.content_type:
            platform_name_key = str(self.platform).lower() 
            valid_content_types = PLATFORM_CONTENT_TYPES.get(platform_name_key, [])
            if self.content_type not in valid_content_types:
                raise ValidationError({
                    'content_type': ValidationError(
                        _("Invalid content type '%(content_type)s' for platform '%(platform)s'. Valid options are: %(options)s"),
                        code='invalid_content_type',
                        params={
                            'content_type': self.content_type,
                            'platform': self.get_platform_display() or self.platform, 
                            'options': ', '.join(valid_content_types)
                        }
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean() 
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.post} on {self.get_platform_display() or self.platform} ({self.get_content_type_display() or self.content_type}) at {self.scheduled_date}"


class PostMedia(models.Model):
    """
    Media file (image/video) attached to a general Post (applies to all platforms).
    """
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='medias', null=True) 
    file = models.FileField(upload_to='post_media/', help_text="Uploaded media file.")
    # Consider adding:
    # order = models.PositiveIntegerField(default=0, help_text="Order of media item in a multi-media post.")
    # alt_text = models.CharField(max_length=255, null=True, blank=True, help_text="Alt text for accessibility.")

    # class Meta:
    #     ordering = ['order']

    def __str__(self):
        return f"Media for Post {self.post.id if self.post else 'Unassigned'}"


class PlatformSpecificScheduleMedia(models.Model):
    """
    Media file attached specifically to a platform-specific scheduled post.
    This allows overriding or adding media for a particular platform.
    """
    platform_specific_schedule = models.ForeignKey(
        PlatformSpecificSchedule,
        on_delete=models.CASCADE,
        related_name='medias'
    )
    file = models.FileField(upload_to='platform_specific_schedule_media/', help_text="Platform-specific uploaded media file.")
    # Consider adding:
    # order = models.PositiveIntegerField(default=0, help_text="Order of media item.")
    # alt_text = models.CharField(max_length=255, null=True, blank=True, help_text="Alt text for accessibility.")

    # class Meta:
    #     ordering = ['order']

    def __str__(self):
        return f"Media for {self.platform_specific_schedule}"


class FetchedPost(models.Model):
    """
    Data fetched from a platform after publishing (for sync, analytics, or auditing).
    """
    schedule = models.ForeignKey(PlatformSpecificSchedule, on_delete=models.CASCADE, related_name='fetched_data')
    platform_post_id = models.CharField(max_length=255, help_text="The ID of the post on the external platform.") 
    caption_fetched = models.TextField(blank=True, null=True, help_text="Caption as it appears on the platform.") 
    media_urls_fetched = models.JSONField(default=list, help_text="List of media URLs fetched from the platform.") 
    
    # Analytics fields
    likes_count = models.PositiveIntegerField(null=True, blank=True, help_text="Number of likes.")
    comments_count = models.PositiveIntegerField(null=True, blank=True, help_text="Number of comments.")
    shares_count = models.PositiveIntegerField(null=True, blank=True, help_text="Number of shares/retweets.")
    reach = models.PositiveIntegerField(null=True, blank=True, help_text="Number of unique users who saw the post.")
    impressions = models.PositiveIntegerField(null=True, blank=True, help_text="Total number of times the post was seen.")
    
    other_metrics = models.JSONField(default=dict, null=True, blank=True, help_text="Other platform-specific metrics.")
    
    fetched_date = models.DateTimeField(auto_now_add=True, help_text="When the post data was fetched.")
    last_updated_from_platform = models.DateTimeField(null=True, blank=True, help_text="When the metrics were last updated from the platform.")

    def __str__(self):
        platform_display = self.schedule.get_platform_display() if self.schedule else "N/A"
        return f"Fetched Post {self.platform_post_id} from {platform_display}"
