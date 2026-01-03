from rest_framework import serializers
from apps.workspace.models import (
    Planning, 
    PlanningPost, PlanningPostType, PlanningPostAssigner,
    PlanningPostPlatformIntent
)



class PlanningPostAssignerSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanningPostAssigner
        fields = ['user', 'profession', 'time']


class PlanningPostPlatformIntentSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    
    class Meta:
        model = PlanningPostPlatformIntent
        fields = ['id', 'platform', 'content_type', 'scheduled_date']


class PlanningPostSerializer(serializers.ModelSerializer):
    planning_post_assigners = PlanningPostAssignerSerializer(many=True)
    platform_intents = PlanningPostPlatformIntentSerializer(many=True, required=False)

    class Meta:
        model = PlanningPost
        fields = ['id', 'type', 'content', 'date', 'status', 'planning_post_assigners', 'platform_intents']

    def create(self, validated_data):
        assigners_data = validated_data.pop('planning_post_assigners', [])
        platform_intents_data = validated_data.pop('platform_intents', [])
        
        # Create planning post first
        planning_post = PlanningPost.objects.create(**validated_data)
        
        # Create assigners
        for assigner_data in assigners_data:
            PlanningPostAssigner.objects.create(planning_post=planning_post, **assigner_data)
        
        # Create platform intents
        for platform_intent_data in platform_intents_data:
            PlanningPostPlatformIntent.objects.create(
                planning_post=planning_post,
                platform=platform_intent_data.get('platform'),
                content_type=platform_intent_data.get('content_type'),
                scheduled_date=platform_intent_data.get('scheduled_date')
            )
        
        return planning_post


class PlanningSerializer(serializers.ModelSerializer):
    # platforms = PlanningPlatformSerializer(many=True)
    planning_posts = PlanningPostSerializer(many=True)

    class Meta:
        model = Planning
        fields = ['customer', 'project', 'controller', 'planning_posts']

    def create(self, validated_data):
        platforms_data = validated_data.pop('platforms', [])
        planning_posts_data = validated_data.pop('planning_posts', [])

        planning = Planning.objects.create(**validated_data)

        # for platform_data in platforms_data:
        #     PlanningPlatform.objects.create(planning=planning, **platform_data)

        for planning_post_data in planning_posts_data:
            assigners_data = planning_post_data.pop('planning_post_assigners', [])
            platform_intents_data = planning_post_data.pop('platform_intents', [])
            
            planning_post = PlanningPost.objects.create(planning=planning, **planning_post_data)
            
            for assigner_data in assigners_data:
                PlanningPostAssigner.objects.create(planning_post=planning_post, **assigner_data)
                
            for platform_intent_data in platform_intents_data:
                PlanningPostPlatformIntent.objects.create(
                    planning_post=planning_post,
                    platform=platform_intent_data.get('platform'),
                    content_type=platform_intent_data.get('content_type'),
                    scheduled_date=platform_intent_data.get('scheduled_date')
                )

        return planning
    

class PlanningPostAssignerUpdateSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(write_only=True, required=False)
    class Meta:
        model = PlanningPostAssigner
        fields = ['id', 'user', 'profession', 'time']


class PlanningPostUpdateSerializer(serializers.ModelSerializer):
    planning_post_assigners = PlanningPostAssignerUpdateSerializer(many=True)
    platform_intents = PlanningPostPlatformIntentSerializer(many=True, required=False)
    id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = PlanningPost
        fields = ['id', 'type', 'content', 'date', 'status', 'planning_post_assigners', 'platform_intents', 'is_publishable']

    def create(self, validated_data):
        assigners_data = validated_data.pop('planning_post_assigners', [])
        platform_intents_data = validated_data.pop('platform_intents', [])
        
        # Remove id if it exists to let the database auto-generate it
        if 'id' in validated_data:
            validated_data.pop('id')
        
        # Create planning post first
        planning_post = PlanningPost.objects.create(**validated_data)
        
        # Create assigners
        for assigner_data in assigners_data:
            if 'id' in assigner_data:
                assigner_data.pop('id')
            PlanningPostAssigner.objects.create(planning_post=planning_post, **assigner_data)
        
        # Create platform intents
        for platform_intent_data in platform_intents_data:
            if 'id' in platform_intent_data:
                platform_intent_data.pop('id')
            PlanningPostPlatformIntent.objects.create(
                planning_post=planning_post,
                platform=platform_intent_data.get('platform'),
                content_type=platform_intent_data.get('content_type'),
                scheduled_date=platform_intent_data.get('scheduled_date')
            )
        
        return planning_post


class PlanningUpdateSerializer(serializers.ModelSerializer):
    # platforms = PlanningPlatformSerializer(many=True)
    planning_posts = PlanningPostUpdateSerializer(many=True)

    class Meta:
        model = Planning
        fields = ['customer', 'project', 'controller', 'planning_posts']

    def update(self, instance, validated_data):
        # Update simple fields on the Planning instance
        instance.customer = validated_data.get('customer', instance.customer)
        instance.project = validated_data.get('project', instance.project)
        instance.controller = validated_data.get('controller', instance.controller)
        instance.save()

        # Update platforms (nested relationship)
        # platforms_data = validated_data.pop('platforms', None)
        # if platforms_data is not None:
        #     # Clear existing platforms and create new ones
        #     instance.platforms.all().delete()
        #     for platform_data in platforms_data:
        #         PlanningPlatform.objects.create(planning=instance, **platform_data)

        # Update planning posts (nested relationship)
        planning_posts_data = validated_data.pop('planning_posts', None)
        if planning_posts_data is not None:
            existing_posts = {post.id: post for post in instance.planning_posts.all()}
            received_post_ids = {post_data.get('id') for post_data in planning_posts_data if post_data.get('id')}

            # No deletion - only update existing posts or create new ones
            # This supports pagination scenarios where only a subset of data is sent

            for planning_post_data in planning_posts_data:
                post_id = planning_post_data.get('id', None)
                assigners_data = planning_post_data.pop('planning_post_assigners', [])
                platform_intents_data = planning_post_data.pop('platform_intents', [])

                if post_id and post_id in existing_posts:
                    # Update existing post
                    planning_post = existing_posts[post_id]
                    for attr, value in planning_post_data.items():
                        setattr(planning_post, attr, value)
                    planning_post.save()
                else:
                    # Remove id if it exists for new posts
                    if 'id' in planning_post_data:
                        planning_post_data.pop('id')
                    # Create new post
                    planning_post = PlanningPost.objects.create(planning=instance, **planning_post_data)

                # Update assigners
                existing_assigners = {assigner.id: assigner for assigner in planning_post.planning_post_assigners.all()}
                received_assigner_ids = {assigner_data.get('id') for assigner_data in assigners_data if assigner_data.get('id')}

                # Delete assigners not in received data
                assigners_to_delete = [assigner for assigner_id, assigner in existing_assigners.items() if assigner_id not in received_assigner_ids]
                for assigner in assigners_to_delete:
                    assigner.delete()

                for assigner_data in assigners_data:
                    assigner_id = assigner_data.get('id', None)
                    if assigner_id and assigner_id in existing_assigners:
                        assigner = existing_assigners[assigner_id]
                        for attr, value in assigner_data.items():
                            setattr(assigner, attr, value)
                        assigner.save()
                    else:
                        # Remove id if it exists for new assigners
                        if 'id' in assigner_data:
                            assigner_data.pop('id')
                        PlanningPostAssigner.objects.create(planning_post=planning_post, **assigner_data)

                # Update platform intents
                existing_intents = {intent.id: intent for intent in planning_post.platform_intents.all()}
                received_intent_ids = {intent_data.get('id') for intent_data in platform_intents_data if intent_data.get('id')}

                # No deletion - only update existing intents or create new ones
                # This supports pagination scenarios where only a subset of data is sent

                for intent_data in platform_intents_data:
                    intent_id = intent_data.get('id', None)
                    if intent_id and intent_id in existing_intents:
                        # Update existing intent
                        intent = existing_intents[intent_id]
                        intent.platform = intent_data.get('platform', intent.platform)
                        intent.content_type = intent_data.get('content_type', intent.content_type)
                        intent.scheduled_date = intent_data.get('scheduled_date', intent.scheduled_date)
                        intent.save()
                    else:
                        # Remove id if it exists for new intents
                        if 'id' in intent_data:
                            intent_data.pop('id')
                        # Use get_or_create to handle unique constraint
                        intent, created = PlanningPostPlatformIntent.objects.get_or_create(
                            planning_post=planning_post,
                            platform=intent_data.get('platform'),
                            content_type=intent_data.get('content_type'),
                            defaults={'scheduled_date': intent_data.get('scheduled_date')}
                        )
                        # If not created (already exists), update the scheduled_date
                        if not created:
                            intent.scheduled_date = intent_data.get('scheduled_date', intent.scheduled_date)
                            intent.save()

        return instance

