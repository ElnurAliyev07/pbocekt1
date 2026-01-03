from rest_framework import serializers


class CategorySerializer(serializers.Serializer):
    id = serializers.CharField()
    name = serializers.CharField()


class InstagramAccountSerializer(serializers.Serializer):
    id = serializers.CharField()  # Page ID
    name = serializers.CharField()
    access_token = serializers.CharField(write_only=True)  # Bu genellikle dışarıya gösterilmez.
    category = serializers.CharField()
    category_list = CategorySerializer(many=True)
    tasks = serializers.ListField(child=serializers.CharField())


class InstagramMediaPublishSerializer(serializers.Serializer):
    medias = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=False,
        help_text="A list of images or videos to publish."
    )
    media_type = serializers.ChoiceField(
        choices=["story", "reels", "post", "carousel"],
        help_text="Type of media to publish: 'image' or 'video'."
    )
    caption = serializers.CharField(required=False)
    cover_url=serializers.CharField(required=False)
    thumb_offset=serializers.IntegerField(required=False)