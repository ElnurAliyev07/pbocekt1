from django.contrib.auth import get_user_model 
from django.contrib.auth.password_validation import validate_password
from django.utils.translation import gettext as _
from django.core.exceptions import ValidationError
from typing import Any, Dict, Optional, Type, TypeVar

from rest_framework import serializers
from drf_extra_fields.fields import Base64ImageField
from drf_spectacular.utils import extend_schema_field

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from utils.serializers.password_field import PasswordField
from apps.user.tasks import send_registration_otp
from apps.user.models import Profile, Profession, Skill, UserLanguage, Language, Education, Experience, ProfileProfession, ProfileSalaryType
from django.utils import timezone
from rest_framework_simplejwt.serializers import TokenRefreshSerializer


from apps.workspace.models import Subtask, TaskAssignedMember

from rest_framework_simplejwt.settings import api_settings

User = get_user_model()


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = '__all__'


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'
        
        
class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = '__all__'
        
        
        
class UserLanguageSerializer(serializers.ModelSerializer):
    language = LanguageSerializer()
    class Meta:
        model = UserLanguage
        fields = ('id', 'language', 'level')


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = ('id', 'institution', 'started_year', 'finished_year', 'description')


class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = ('id', 'institution', 'started_year', 'finished_year', 'description')


class ProfileSalaryTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfileSalaryType
        fields = '__all__'


class UserProfileDetailSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    profession = serializers.SerializerMethodField()
    other_professions = serializers.SerializerMethodField()
    skills = SkillSerializer(many = True)
    salaries = ProfileSalaryTypeSerializer(many = True)
    user_languages = UserLanguageSerializer(many = True)
    experiences =  ExperienceSerializer(many = True)
    educations =  EducationSerializer(many = True)

# 
    class Meta:
        model = Profile
        fields = (
            'id',
            'image',
            'background_image',
            'description',
            'phone_number',
            'facebook_link',
            'instagram_link',
            'tiktok_link',
            'youtube_link',
            'profession',   
            'other_professions',
            'description',
            'skills',
            'salaries',
            'user_languages',
            'gender',
            'date_of_birth',
            'rating',
            'experiences',
            'educations',
            'location',
            'is_freelancer'
        )

    def to_representation(self, instance):
        # Get the default representation first
        representation = super().to_representation(instance)
        
        # Add the image URL for output representation if request context is available        
        return representation

    def get_image(self, obj):
        return obj.get_image()
    
    def get_profession(self, obj):
        main_profession = obj.profile_professions.filter(is_main=True).first()
        return ProfessionSerializer(main_profession.profession).data if main_profession else None
    
    
    def get_other_professions(self, obj):
        other_professions = obj.profile_professions.filter(is_main=False).values_list('profession', flat=True)
        return ProfessionSerializer(Profession.objects.filter(id__in=other_professions), many=True).data
        
    def to_representation(self, instance):
            """
            Customizes the GET response to include status as a dictionary.
            """
            representation = super().to_representation(instance)
            # Modify the status field for GET requests
            representation['gender'] = {
                "key": instance.gender,
                "label": instance.get_gender_display(),
            }
            return representation
    
    
class UserProfileListSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
  
# 
    class Meta:
        model = Profile
        fields = (
            'id',
            'image',
            'phone_number',
            'rating',
        )

    def to_representation(self, instance):
        # Get the default representation first
        representation = super().to_representation(instance)
        
        # Add the image URL for output representation if request context is available        
        return representation

    def get_image(self, obj):
        return obj.get_image()
    
    
    
    
class UserProfilePostSerializer(serializers.ModelSerializer):
    image = Base64ImageField(required=False, allow_null=True)
    description = serializers.CharField(
        required=False, allow_blank=True, max_length=1000
    )
    phone_number = serializers.CharField(
        required=False, allow_blank=True, max_length=20
    )
    facebook_link = serializers.URLField(
        required=False, allow_blank=True
    )
    instagram_link = serializers.URLField(
        required=False, allow_blank=True
    )
    tiktok_link = serializers.URLField(
        required=False, allow_blank=True
    )
    youtube_link = serializers.URLField(
        required=False, allow_blank=True
    )

    # Ekstra alanlar: Profile modelinde varsa ekle
    linkedin_link = serializers.URLField(
        required=False, allow_blank=True
    ) if hasattr(Profile, 'linkedin_link') else None

    twitter_link = serializers.URLField(
        required=False, allow_blank=True
    ) if hasattr(Profile, 'twitter_link') else None

    website = serializers.URLField(
        required=False, allow_blank=True
    ) if hasattr(Profile, 'website') else None

    address = serializers.CharField(
        required=False, allow_blank=True, max_length=255
    ) if hasattr(Profile, 'address') else None

    city = serializers.CharField(
        required=False, allow_blank=True, max_length=100
    ) if hasattr(Profile, 'city') else None

    country = serializers.CharField(
        required=False, allow_blank=True, max_length=100
    ) if hasattr(Profile, 'country') else None

    birthday = serializers.DateField(
        required=False, allow_null=True
    ) if hasattr(Profile, 'birthday') else None

    gender = serializers.ChoiceField(
        required=False, allow_null=True, choices=getattr(Profile, 'GENDER_CHOICES', [])
    ) if hasattr(Profile, 'gender') and hasattr(Profile, 'GENDER_CHOICES') else None

    profession = serializers.CharField(
        required=False, allow_blank=True, max_length=100
    ) if hasattr(Profile, 'profession') else None

    company = serializers.CharField(
        required=False, allow_blank=True, max_length=100
    ) if hasattr(Profile, 'company') else None

    education = serializers.CharField(
        required=False, allow_blank=True, max_length=255
    ) if hasattr(Profile, 'education') else None

    interests = serializers.CharField(
        required=False, allow_blank=True, max_length=255
    ) if hasattr(Profile, 'interests') else None

    class Meta:
        model = Profile
        fields = [
            'image',
            'description',
            'phone_number',
            'facebook_link',
            'instagram_link',
            'tiktok_link',
            'youtube_link',
        ]
        # Profile modelinde varsa ekstra alanları da ekle
        extra_fields = [
            'linkedin_link', 'twitter_link', 'website', 'address', 'city', 'country',
            'birthday', 'gender', 'profession', 'company', 'education', 'interests'
        ]
        for field in extra_fields:
            if hasattr(Profile, field):
                fields.append(field)

    def validate_phone_number(self, value):
        if value and not value.replace('+', '').replace(' ', '').isdigit():
            raise serializers.ValidationError("Telefon numarası sadece rakamlardan oluşmalıdır.")
        return value

    def validate(self, attrs):
        social_fields = [
            'facebook_link', 'instagram_link', 'tiktok_link', 'youtube_link',
            'linkedin_link', 'twitter_link', 'website'
        ]
        for field in social_fields:
            if field in attrs and attrs[field]:
                link = attrs[field]
                if not link.startswith(('http://', 'https://')):
                    raise serializers.ValidationError({field: "Link 'http://' veya 'https://' ile başlamalıdır."})
        return attrs

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['image_url'] = instance.get_image() if hasattr(instance, 'get_image') else None
        return representation


class ActivePeriodSerializer(serializers.Serializer):
    task = serializers.CharField()
    subtask = serializers.CharField()
    start = serializers.DateTimeField()
    end = serializers.DateTimeField()
    
    
class UserDetailSerializer(serializers.ModelSerializer):
    user_profile = UserProfileDetailSerializer()
    active_periods = serializers.SerializerMethodField()
    class Meta:
        model = User
        fields = (
            'id',
            'full_name',
            'first_name',
            'last_name',
            'email',
            'user_profile',
            'active_periods',
            'created'
        )

        
    @extend_schema_field(ActivePeriodSerializer(many=True))   
    def get_active_periods(self, user):
        """
        Kullanıcının aktif olduğu zaman dilimlerini hesaplar ve döner.
        """
        # Kullanıcıya atanmış subtasks'i filtrele
        assigned_memberships = TaskAssignedMember.objects.filter(user=user)
        subtasks = Subtask.objects.filter(
            assigned_to__in=assigned_memberships,
            started_date__gte=timezone.now()
        ).order_by('started_date')

        if not subtasks.exists():
            return []

        # Kullanıcının aktif olduğu zaman dilimlerini oluştur
        active_periods = []
        for subtask in subtasks:
            if subtask.deadline >= timezone.now():
                active_periods.append({
                    "subtask": subtask.pk,     # Subtask açıklaması
                    "task": subtask.task.pk,     # Subtask açıklaması
                    "start": subtask.started_date,
                    "end": subtask.deadline
                })

        return active_periods


class UserListSerializer(serializers.ModelSerializer):
    user_profile = UserProfileListSerializer()
    active_periods = serializers.SerializerMethodField()
    class Meta:
        model = User
        fields = (
            'id',
            'full_name',
            'first_name',
            'last_name',
            'email',
            'user_profile',
            'active_periods',
            # 'created'
        )

        
    @extend_schema_field(ActivePeriodSerializer(many=True))   
    def get_active_periods(self, user):
        """
        Kullanıcının aktif olduğu zaman dilimlerini hesaplar ve döner.
        """
        # Kullanıcıya atanmış subtasks'i filtrele
        assigned_memberships = TaskAssignedMember.objects.filter(user=user)
        subtasks = Subtask.objects.filter(
            assigned_to__in=assigned_memberships,
            started_date__gte=timezone.now()
        ).order_by('started_date')

        if not subtasks.exists():
            return []

        # Kullanıcının aktif olduğu zaman dilimlerini oluştur
        active_periods = []
        for subtask in subtasks:
            if subtask.deadline >= timezone.now():
                active_periods.append({
                    "subtask": subtask.pk,     # Subtask açıklaması
                    "task": subtask.task.pk,     # Subtask açıklaması
                    "start": subtask.started_date,
                    "end": subtask.deadline
                })

        return active_periods


class RegisterSerializer(serializers.ModelSerializer):
    password = PasswordField(write_only=True,  validators=[validate_password])
    password_confirm = PasswordField(write_only=True)

    class Meta:
        model = User
        extra_kwargs = {"password": {"write_only": True}}
        fields = (
            'id',
            'first_name',
            'last_name',
            'email',
            'password',
            'password_confirm'
        )

    def validate(self, attrs):
        password = attrs.get('password', '')
        password_confirm = self.initial_data.get('password_confirm', '')

        if not password_confirm:
            raise serializers.ValidationError({
                'password_confirm': _('This field is required.'),
            })
        
        if password != password_confirm:
            raise serializers.ValidationError({
                'password_confirm': _("Passwords do not match."),
            })
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')  # Remove password_confirm from validated_data
        user = User(
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            email=validated_data['email']
        )
        user.set_password(validated_data['password'])
        user.is_active = False
        user.save()
        send_registration_otp.delay(user.email)
        return user
    



class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Profile güncellemesi için nested serializer."""
    main_profession = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    image = Base64ImageField(required=False, allow_null=True)
    background_image = Base64ImageField(required=False, allow_null=True)
    skills = serializers.ListField(write_only=True, required=False)
    experiences = ExperienceSerializer(many=True, required=False)
    educations = EducationSerializer(many=True, required=False)
    user_languages = UserLanguageSerializer(many=True, required=False)
    description = serializers.CharField(required=False, allow_blank=True, max_length=1000)
    phone_number = serializers.CharField(required=False, allow_blank=True, allow_null=True, max_length=20)
    facebook_link = serializers.URLField(required=False, allow_blank=True)
    instagram_link = serializers.URLField(required=False, allow_blank=True)
    tiktok_link = serializers.URLField(required=False, allow_blank=True)
    youtube_link = serializers.URLField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True, max_length=255)  # location alanı eklendi
    salaries = ProfileSalaryTypeSerializer(many = True, required=False)
    class Meta:
        model = Profile
        fields = (
            'image', 'background_image', 'description', 'phone_number', 'facebook_link',
            'instagram_link', 'tiktok_link', 'youtube_link', 'gender',
            'date_of_birth', 'skills', 'user_languages', 'experiences', 'educations', 'location',
            'main_profession', 'salaries', 'is_freelancer'
        )
        extra_kwargs = {field: {'required': False} for field in fields}

class UserUpdateSerializer(serializers.ModelSerializer):
    """User ve nested Profile güncellemesi için ana serializer."""
    user_profile = ProfileUpdateSerializer(required=False)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'user_profile')

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('user_profile', None)

        # 1. User alanlarını güncelle
        instance = super().update(instance, validated_data)

        # 2. Profile alanlarını güncelle
        if profile_data:
            profile_instance = instance.user_profile

            # One-to-Many ilişkili alanları ve alan eşleşmelerini tanımla
            one_to_many_fields = {
                'skills': {'model': Skill, 'main_field': 'name'},
                'experiences': {'model': Experience, 'main_field': 'institution'},
                'educations': {'model': Education, 'main_field': 'institution'}
            }

            for field_name, field_info in one_to_many_fields.items():
                if field_name in profile_data:
                    items_data = profile_data.pop(field_name)
                    model = field_info['model']
                    main_field = field_info['main_field']

                    # Önce mevcut olanları sil
                    getattr(profile_instance, field_name).all().delete()

                    # Sonra yenilerini toplu halde oluştur
                    new_items = []
                    for item in items_data:
                        if isinstance(item, dict):
                            new_items.append(model(profile=profile_instance, **item))
                        elif isinstance(item, str):
                            required_fields = [f.name for f in model._meta.fields if not f.null and f.name not in ['id', 'profile'] and f.name != main_field]
                            if required_fields:
                                continue
                            new_items.append(model(profile=profile_instance, **{main_field: item}))
                    if new_items:
                        model.objects.bulk_create(new_items)

            # user_languages için özel güncelleme
            if 'user_languages' in profile_data:
                user_languages_data = profile_data.pop('user_languages')
                # Mevcutları silmek yerine upsert yapacağız
                existing_lang_ids = []
                for item in user_languages_data:
                    if not item or not item.get('level') or not item.get('language'):
                        continue
                    # Language upsert
                    lang = item.get('language')
                    if isinstance(lang, dict):
                        lang_id = lang.get('id')
                        if lang_id:
                            lang_obj = Language.objects.filter(id=lang_id).first()
                            if lang_obj:
                                for k, v in lang.items():
                                    if k != 'id':
                                        setattr(lang_obj, k, v)
                                lang_obj.save()
                            else:
                                lang_obj = Language.objects.create(**{k: v for k, v in lang.items() if k != 'id'})
                        else:
                            lang_obj, _ = Language.objects.get_or_create(name=lang.get('name'))
                        item['language'] = lang_obj
                    elif isinstance(lang, str):
                        lang_obj, _ = Language.objects.get_or_create(name=lang)
                        item['language'] = lang_obj
                    elif isinstance(lang, int):
                        lang_obj = Language.objects.filter(id=lang).first()
                        item['language'] = lang_obj

                    # UserLanguage upsert
                    ul_id = item.get('id')
                    if ul_id:
                        ul_obj = UserLanguage.objects.filter(id=ul_id, user_profile=profile_instance).first()
                        if ul_obj:
                            for k, v in item.items():
                                if k != 'id':
                                    setattr(ul_obj, k, v)
                            ul_obj.save()
                            existing_lang_ids.append(ul_obj.id)
                            continue
                    # Yeni UserLanguage oluştur
                    ul_obj = UserLanguage.objects.create(user_profile=profile_instance, **{k: v for k, v in item.items() if k != 'id'})
                    existing_lang_ids.append(ul_obj.id)
                # Eski ve güncellenmeyen UserLanguage kayıtlarını sil
                profile_instance.user_languages.exclude(id__in=existing_lang_ids).delete()

            # Diğer basit profile alanlarını güncelle
            # Sadece ManyToMany veya reverse relation olmayan alanlara setattr uygula
            # ManyToMany ve reverse relation alanlarını atlamalıyız
            m2m_field_names = set(
                [field.name for field in profile_instance._meta.many_to_many] +
                [rel.get_accessor_name() for rel in profile_instance._meta.related_objects]
            )
            for attr, value in profile_data.items():
                if attr in m2m_field_names:
                    continue  # ManyToMany veya reverse relation ise atla
                setattr(profile_instance, attr, value)

            profile_instance.save()

        # Main profession güncelleme
        # profile_data burada None olabilir, o yüzden korumalı çekelim
        main_profession_name = None
        if profile_data:
            main_profession_name = profile_data.pop('main_profession', None)
        if main_profession_name:
            profession_obj, _ = Profession.objects.get_or_create(name=main_profession_name)
            # Tüm mevcut ana meslekleri is_main=False yap
            ProfileProfession.objects.filter(profile=profile_instance, is_main=True).update(is_main=False)
            # Varsa, ilgili ProfileProfession'u güncelle, yoksa oluştur
            prof_prof, created = ProfileProfession.objects.get_or_create(
                profile=profile_instance,
                profession=profession_obj,
                defaults={'is_main': True}
            )
            if not created:
                prof_prof.is_main = True
                prof_prof.save()

        # Salaries güncelleme
        salaries_data = None
        if profile_data:
            salaries_data = profile_data.pop('salaries', None)
        if salaries_data is not None:
            existing_salary_ids = []
            for item in salaries_data:
                if not item:
                    continue
                sal_id = item.get('id')
                if sal_id:
                    sal_obj = ProfileSalaryType.objects.filter(id=sal_id, profile=profile_instance).first()
                    if sal_obj:
                        for k, v in item.items():
                            if k != 'id':
                                setattr(sal_obj, k, v)
                        sal_obj.save()
                        existing_salary_ids.append(sal_obj.id)
                        continue
                # Yeni salary oluştur
                sal_obj = ProfileSalaryType.objects.create(
                    profile=profile_instance,
                    salary_type=item.get('salary_type'),
                    amount=item.get('amount'),
                    is_visible=item.get('is_visible', True)
                )
                existing_salary_ids.append(sal_obj.id)
            # Eski ve güncellenmeyen salary kayıtlarını sil
            profile_instance.salaries.exclude(id__in=existing_salary_ids).delete()
        return instance

class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()




class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Tokenlar
        refresh = self.get_token(self.user)
        data['refresh'] = str(refresh)
        data['access'] = str(refresh.access_token)

        # Kullanıcı bilgilerini serialize ederek ekle
        request = self.context.get('request', None)
        data['user'] = UserDetailSerializer(self.user, context={'request': request}).data        
        return data


class CustomTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs: Dict[str, Any]) -> Dict[str, str]:
        refresh = self.token_class(attrs["refresh"])

        data = {"access": str(refresh.access_token), "refresh": str(refresh)}
        user_id = refresh.payload.get('user_id')
        
        # User modelini import et
        User = get_user_model()
        
        # Kullanıcıyı bul
        user = User.objects.get(id=user_id)


        # if api_settings.ROTATE_REFRESH_TOKENS:
        #     if api_settings.BLACKLIST_AFTER_ROTATION:
        #         try:
        #             # Attempt to blacklist the given refresh token
        #             refresh.blacklist()
        #         except AttributeError:
        #             # If blacklist app not installed, `blacklist` method will
        #             # not be present
        #             pass

        #     refresh.set_jti()
        #     refresh.set_exp()
        #     refresh.set_iat()

        #     data["refresh"] = str(refresh)
        request = self.context.get('request', None)
        data['user'] = UserDetailSerializer(user, context={'request': request}).data
        return data


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    skills = serializers.ListField(required=False)
    user_languages = serializers.ListField(required=False)
    experiences = serializers.ListField(required=False)
    educations = serializers.ListField(required=False)
    image = Base64ImageField(required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_blank=True, max_length=1000)
    phone_number = serializers.CharField(required=False, allow_blank=True, max_length=20)
    facebook_link = serializers.URLField(required=False, allow_blank=True)
    instagram_link = serializers.URLField(required=False, allow_blank=True)
    tiktok_link = serializers.URLField(required=False, allow_blank=True)
    youtube_link = serializers.URLField(required=False, allow_blank=True)

    class Meta:
        model = Profile
        fields = [
            'image', 'description', 'phone_number', 'facebook_link', 'instagram_link', 'tiktok_link', 'youtube_link',
            'skills', 'user_languages', 'experiences', 'educations'
        ]

    def update(self, instance, validated_data):
        m2m_fields = ['skills', 'user_languages', 'experiences', 'educations']
        for field in m2m_fields:
            if field in validated_data:
                values = []
                for item in validated_data[field]:
                    if isinstance(item, dict):
                        # Yeni skill ekle
                        model = instance._meta.get_field(field).related_model
                        obj, _ = model.objects.get_or_create(**item)
                        values.append(obj.pk)
                    else:
                        values.append(item)
                getattr(instance, field).set(values)
                validated_data.pop(field)
        # Diğer alanlar
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance