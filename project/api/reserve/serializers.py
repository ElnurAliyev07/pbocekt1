from rest_framework import serializers

from utils.api.serialiers.base_64 import Base64FileField

from apps.reserve.models import Post, PlatformSpecificSchedule, PostMedia, Hashtag, MentionedUser, PlatformSpecificScheduleMedia

class HashtagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ['id', 'name']


class MentionedUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = MentionedUser
        fields = ['id', 'username']


class PlatformSpecificScheduleMediaListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformSpecificScheduleMedia
        fields = ['id', 'file']


class PlatformSpecificScheduleListSerializer(serializers.ModelSerializer):
    medias = PlatformSpecificScheduleMediaListSerializer(many=True, read_only=True)
    hashtags = HashtagSerializer(many=True, read_only=True)
    mentioned_users = MentionedUserSerializer(many=True, read_only=True)

    class Meta:
        model = PlatformSpecificSchedule
        fields = [
            'id', 'content_override', 'platform', 'content_type',
            'scheduled_date', 'published_date', 'status', 'medias',
            'first_comment', 'hashtags', 'mentioned_users',
            'retry_count', 'last_retry_attempt_at', 'error_message', 'publishing_task_id',
            # New platform-specific fields
            'title', 'description', 'tags_input', 'category', 'music', 'effects',
            'cover_image', 'thumbnail', 'duration', 'aspect_ratio', 'slides_count',
            'location', 'link'
        ]
        read_only_fields = ('published_date', 'last_retry_attempt_at')


class PostMediaListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostMedia
        fields = ['id', 'file']


class PostMediaCreateSerializer(serializers.ModelSerializer):
    file = Base64FileField()
    class Meta:
        model = PostMedia
        fields = ['id', 'file', 'post']


class ReservePostSerializer(serializers.ModelSerializer):
    platform_schedules = PlatformSpecificScheduleListSerializer(many=True, read_only=True)
    medias = PostMediaListSerializer(many=True, read_only=True)
    class Meta:
        model = Post
        fields = '__all__'

class PlatformSpecificScheduleMediaCreateSerializer(serializers.ModelSerializer):
    file = Base64FileField()
    
    class Meta:
        model = PlatformSpecificScheduleMedia
        fields = ['id', 'file']


class HashtagCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ['id', 'name']


class MentionedUserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MentionedUser
        fields = ['id', 'username']


class PlatformSpecificScheduleCreateForReserveSerializer(serializers.ModelSerializer):
    medias = PlatformSpecificScheduleMediaCreateSerializer(many=True, required=False)
    hashtags = HashtagCreateSerializer(many=True, required=False)
    mentioned_users = MentionedUserCreateSerializer(many=True, required=False)

    class Meta:
        model = PlatformSpecificSchedule
        fields = [
            'id', 'content_override', 'platform', 'content_type',
            'scheduled_date', 'published_date', 'medias',
            'first_comment', 'hashtags', 'mentioned_users',
            'retry_count', 'last_retry_attempt_at', 'error_message', 'publishing_task_id',
            # New platform-specific fields
            'title', 'description', 'tags_input', 'category', 'music', 'effects',
            'cover_image', 'thumbnail', 'duration', 'aspect_ratio', 'slides_count',
            'location', 'link'
        ]
        read_only_fields = ('published_date', 'last_retry_attempt_at')


class PostMediaCreateSerializer(serializers.ModelSerializer):
    file = Base64FileField()
    
    class Meta:
        model = PostMedia
        fields = ['id', 'file']
        read_only_fields = ['id', 'post']


class ReservePostCreateSerializer(serializers.ModelSerializer):
    medias = PostMediaCreateSerializer(many=True, required=False)
    platform_schedules = PlatformSpecificScheduleCreateForReserveSerializer(many=True, required=False)

    class Meta:
        model = Post
        fields = ("planning_post", "content", "medias", "platform_schedules", 'scheduled_date', 'joint_post')
        read_only_fields = ['user']


    def create(self, validated_data):
        medias = validated_data.pop('medias', [])
        platform_schedules = validated_data.pop('platform_schedules', [])
        
        # Create the post
        post = Post.objects.create(**validated_data)
        
        # Create associated media files
        for media_data in medias:
            PostMedia.objects.create(post=post, **media_data)
        
        # Create platform-specific schedules with nested objects
        for schedule_data in platform_schedules:
            medias_schedule = schedule_data.pop('medias', [])
            hashtags = schedule_data.pop('hashtags', [])
            mentioned_users = schedule_data.pop('mentioned_users', [])
            
            # Create the platform schedule
            platform_schedule = PlatformSpecificSchedule.objects.create(
                post=post, 
                **schedule_data
            )
            
            # Create associated media for this schedule
            for media_data in medias_schedule:
                PlatformSpecificScheduleMedia.objects.create(
                    platform_specific_schedule=platform_schedule, 
                    **media_data
                )
            
            # Add hashtags and mentioned users
            hashtag_ids = []
            for hashtag in hashtags:
                if isinstance(hashtag, dict):
                    if 'id' in hashtag:
                        hashtag_ids.append(hashtag['id'])
                    elif 'name' in hashtag:
                        # Create hashtag if it doesn't exist
                        hashtag_obj, created = Hashtag.objects.get_or_create(name=hashtag['name'])
                        hashtag_ids.append(hashtag_obj.id)
                else:
                    hashtag_ids.append(hashtag.id)
            
            mentioned_user_ids = []
            for user in mentioned_users:
                if isinstance(user, dict):
                    if 'id' in user:
                        mentioned_user_ids.append(user['id'])
                    elif 'username' in user:
                        # Create mentioned user if it doesn't exist
                        user_obj, created = MentionedUser.objects.get_or_create(username=user['username'])
                        mentioned_user_ids.append(user_obj.id)
                else:
                    mentioned_user_ids.append(user.id)
            
            platform_schedule.hashtags.set(hashtag_ids)
            platform_schedule.mentioned_users.set(mentioned_user_ids)
        
        return post

    
    def update(self, instance, validated_data):
        medias = validated_data.pop('medias', [])
        platform_schedules = validated_data.pop('platform_schedules', [])
        
        # Update the post
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update associated media files
        if medias is not None:
            # Delete existing media files
            instance.medias.all().delete()
            
            # Create new media files
            for media_data in medias:
                PostMedia.objects.create(post=instance, **media_data)
        
        # Update platform-specific schedules
        if platform_schedules is not None:
            # Delete existing platform schedules
            instance.platform_schedules.all().delete()
            
            # Create new platform schedules with nested objects
            for schedule_data in platform_schedules:
                medias_schedule = schedule_data.pop('medias', [])
                hashtags = schedule_data.pop('hashtags', [])
                mentioned_users = schedule_data.pop('mentioned_users', [])
                
                # Create the platform schedule
                platform_schedule = PlatformSpecificSchedule.objects.create(
                    post=instance, 
                    **schedule_data
                )
                
                # Create associated media for this schedule
                for media_data in medias_schedule:
                    PlatformSpecificScheduleMedia.objects.create(
                        platform_specific_schedule=platform_schedule, 
                        **media_data
                    )
                
                # Add hashtags and mentioned users
                hashtag_ids = []
                for hashtag in hashtags:
                    if isinstance(hashtag, dict):
                        if 'id' in hashtag:
                            hashtag_ids.append(hashtag['id'])
                        elif 'name' in hashtag:
                            # Create hashtag if it doesn't exist
                            hashtag_obj, created = Hashtag.objects.get_or_create(name=hashtag['name'])
                            hashtag_ids.append(hashtag_obj.id)
                    else:
                        hashtag_ids.append(hashtag.id)
                
                mentioned_user_ids = []
                for user in mentioned_users:
                    if isinstance(user, dict):
                        if 'id' in user:
                            mentioned_user_ids.append(user['id'])
                        elif 'username' in user:
                            # Create mentioned user if it doesn't exist
                            user_obj, created = MentionedUser.objects.get_or_create(username=user['username'])
                            mentioned_user_ids.append(user_obj.id)
                    else:
                        mentioned_user_ids.append(user.id)
                
                platform_schedule.hashtags.set(hashtag_ids)
                platform_schedule.mentioned_users.set(mentioned_user_ids)
        
        return instance

class ReservePostUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = '__all__'