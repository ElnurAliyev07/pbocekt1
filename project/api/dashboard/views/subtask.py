from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.core.mail import send_mail
from django.conf import settings


from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    UpdateAPIView,
    RetrieveUpdateAPIView,
    CreateAPIView
)

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

from drf_spectacular.utils import extend_schema

from utils.api.pagination.page_number_pagination import CustomPageNumberPagination

from apps.workspace.models import (
    Workspace,
    WorkspaceCategory,
    WorkspaceProject,
    Task,
    Subtask,
    SubtaskStatus,
    TaskSentTo
)
from apps.documents.models import File

from apps.reserve.models import PostMedia, PlatformSpecificScheduleMedia

from utils.api.mixins.response import CustomResponseMixin

from ..serializers.subtask import SubtaskPostSerializer, SubtaskCompletedSerializer, SubtaskAcceptedSerializer, SubtaskAddNoteSerializer, SubtaskListSerializer, SubtaskBulkCreateSerializer, SubtaskCompleteSerializer, SubtaskRejectSerializer
from ..filters.subtask import SubtaskFilter

@extend_schema(tags=['Sub-Tasks'])
class SubtaskListCreateAPIView(ListCreateAPIView):
    serializer_class = SubtaskListSerializer
    queryset = Subtask.objects.all().order_by('started_date')
    permission_classes = [permissions.IsAuthenticated, ]
    filter_backends = [DjangoFilterBackend]
    filterset_class = SubtaskFilter

    def get_serializer_class(self):
        if self.request.method == 'POST' :
            self.serializer_class = SubtaskPostSerializer
        return super().get_serializer_class()
    
    
@extend_schema(tags=['Sub-Tasks'])
class SubtaskBulkCreateView(CreateAPIView):
    serializer_class = SubtaskBulkCreateSerializer
    permission_classes = [permissions.IsAuthenticated, ]

    def create(self, request, *args, **kwargs):
        """
        Birden fazla alt görevi toplu olarak oluşturur.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        created_subtasks = serializer.save()
        return Response(
            {
                "message": "Alt görevler başarıyla oluşturuldu.",
                "subtasks": [subtask.id for subtask in created_subtasks],
            },
            status=status.HTTP_201_CREATED
        )
   
    
@extend_schema(tags=['Sub-Tasks'])
class SubtaskRetrieveUpdateDestroyAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = SubtaskPostSerializer
    queryset = Subtask.objects.all()
    
    def get_serializer_class(self):
        if self.request.method == 'GET' :
            self.serializer_class = SubtaskListSerializer
        return super().get_serializer_class()



@extend_schema(tags=['Sub-Tasks'])
class SubtaskStartAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """
        Start a subtask by changing its status to 'in_progress'.
        Only the assigned user can start the subtask.
        """
        # Subtask objesini getir veya 404 döndür
        subtask = get_object_or_404(Subtask, pk=pk)

        # ⚠️ Subtask zaten tamamlandıysa, başlatılamaz
        if subtask.subtask_status == 'completed':
            return Response(
                {"detail": "Bu subtask artıq tamamlanıb və başladılması mümkün deyil."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        # if subtask.subtask_status == 'pending':
        #     return Response(
        #         {"detail": "Task gözləmədədir. Bu taskın başlaması üçün `must be done` statusunda olmalıdır"},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )
        # ⚠️ Subtask daha önceden başlatılmışsa tekrar başlatılamaz
        if subtask.subtask_status == 'in_progress':
            return Response(
                {"detail": "Bu subtask artıq başlatılıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 🔐 Kullanıcı bu subtask üzerinde işlem yapma yetkisine sahip mi?
        if not subtask.assigned_to or request.user != subtask.assigned_to.user:
            return Response(
                {"detail": "Bu subtask üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # 🟢 Subtask durumunu 'in_progress' olarak güncelle
        subtask.subtask_status = 'in_progress'
        subtask.save()

        return Response(
            {
                "detail": "Subtask uğurla başlandı.",
                "subtask_status": subtask.subtask_status,
                "subtask_id": subtask.id,
                "assigned_to": subtask.assigned_to.user.username if subtask.assigned_to else None,
            },
            status=status.HTTP_200_OK,
        )
        

    
@extend_schema(tags=['Sub-Tasks'])
class SubtaskCompleteAPIView(UpdateAPIView):
    queryset = Subtask.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    serializer_class = SubtaskCompleteSerializer

    def update(self, request, *args, **kwargs):
        """
        Mark a subtask as completed if feedback_text or feedback_files are provided in the request.
        """
        subtask = self.get_object()

        # Subtask zaten tamamlanmış mı?
        if subtask.subtask_status == 'completed':
            return Response(
                {"detail": "Bu subtask artıq tamamlanıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Kullanıcı yetkisini kontrol et
        if not subtask.assigned_to or request.user != subtask.assigned_to.user:
            return Response(
                {"detail": "Bu subtask üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Serializer ile gelen veriyi doğrula
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Veriyi işle
        feedback_text = serializer.validated_data.get('feedback_text')
        feedback_files = serializer.validated_data.get('feedback_files')

        if feedback_text:
            subtask.feedback_text = feedback_text

        # Mevcut feedback dosyalarını sil
        if subtask.feedback_files.exists():
            for file in subtask.feedback_files.all():
                file.delete()
            subtask.feedback_files.clear()

        # Yeni feedback dosyalarını ekle
        if feedback_files:
            for file in feedback_files:
                content_type = ContentType.objects.get_for_model(Subtask)
                uploaded_file = File.objects.create(
                    file=file,
                    content_type=content_type,
                    object_id=subtask.id,
                    user=request.user
                )
                subtask.feedback_files.add(uploaded_file)

        # Subtask'ı tamamla
        subtask.subtask_status = 'completed'
        subtask.completed = True
        subtask.save()

        return Response(
            {
                "detail": "Subtask uğurla tamamlandı.",
                "subtask_status": subtask.subtask_status,
                "completed": subtask.completed,
                "subtask_id": subtask.id,
            },
            status=status.HTTP_200_OK,
        )
        
@extend_schema(tags=['Sub-Tasks'])
class SubtaskAcceptAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """
        Accept a subtask by changing its status to 'accepted'.
        Only the subtask checker can accept the subtask.
        """
        subtask = get_object_or_404(Subtask, pk=pk)
        # Subtask yalnızca tamamlanmışsa kabul edilebilir
        if subtask.subtask_status != 'completed':
            return Response(
                {"detail": "Subtask yalnızca tamamlandıktan sonra qəbul edilə bilər."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        
        if subtask.task.is_social_media_task:
            post = subtask.task.post

            # Instagram post caption için platform schedule'ı güncelle
            if subtask.subtask_types.filter(type='instagram_post_caption').exists():
                platform_schedule = post.platform_schedules.filter(
                    platform='instagram',
                    content_type='post'
                ).first()
                
                if platform_schedule:
                    platform_schedule.content_override = subtask.feedback_text
                    platform_schedule.save()
            
            if subtask.subtask_types.filter(type='instagram_post_media').exists():
                platform_schedule = post.platform_schedules.filter(
                    platform='instagram',
                    content_type='post'
                ).first()
                if platform_schedule:
                    # Mevcut medya dosyalarını temizle
                    platform_schedule.medias.all().delete()

                    # Yeni medya dosyalarını ekle
                    if subtask.feedback_files.exists():
                        for file_obj in subtask.feedback_files.all():
                            PlatformSpecificScheduleMedia.objects.create(
                                platform_specific_schedule=platform_schedule,
                                file=file_obj.file 
                            )
                    platform_schedule.save()

        # Durumu 'accepted' olarak güncelle
        subtask.subtask_status = 'accepted'
        subtask.completed = True
        subtask.save()

        return Response(
            {
                "detail": "Subtask uğurla qəbul edildi.",
                "subtask_status": subtask.subtask_status,
            },
            status=status.HTTP_200_OK,
        )
        
@extend_schema(tags=['Sub-Tasks'])
# class SubtaskRejectAPIView(CreateAPIView):
class SubtaskRejectAPIView(UpdateAPIView):
    queryset = Subtask.objects.all()
    serializer_class = SubtaskRejectSerializer
    lookup_field = 'pk'

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        
        if serializer.is_valid():
            self.perform_update(serializer)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def perform_update(self, serializer):
        serializer.save()
    
    def send_subtask_rejection_email(subtask, user_email):
        """
        Subtask reddedildiğinde kullanıcıya bilgi e-postası gönderir.
        """
        subject = f"Subtask Reddedildi: {subtask.title}"
        message = (
            f"Merhaba,\n\n"
            f"'{subtask.title}' adlı subtask reddedildi.\n"
            f"Neden: {subtask.rejected_reason}\n"
            f"Başlangıç Tarihi: {subtask.started_date}\n"
            f"Bitiş Tarihi: {subtask.deadline}\n\n"
            f"Zincirdeki sonraki adımları kontrol etmeyi unutmayın.\n\n"
            f"Saygılarımızla,\n"
            f"Proje Yönetim Ekibi"
        )
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [user_email]

        send_mail(subject, message, from_email, recipient_list)

# @extend_schema(tags=['Sub-Tasks'])
# class SubtaskCompletedAPIView(RetrieveUpdateAPIView):
#     serializer_class = SubtaskCompletedSerializer
#     queryset = Subtask.objects.all()


# @extend_schema(tags=['Sub-Tasks'])
# class SubtaskAcceptAPIView(RetrieveUpdateAPIView):
#     serializer_class = SubtaskAcceptedSerializer
#     queryset = Subtask.objects.all()


# @extend_schema(tags=['Sub-Tasks'])
# class SubtaskAddNoteAPIView(UpdateAPIView):
#     serializer_class = SubtaskAddNoteSerializer
#     queryset = SubtaskStatus.objects.all()

@extend_schema(tags=['Sub-Tasks'])
class SubtaskResultUpdateAPIView(UpdateAPIView):
    queryset = Subtask.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    serializer_class = SubtaskCompleteSerializer # Assuming SubtaskCompleteSerializer can handle feedback_text and feedback_files

    def update(self, request, *args, **kwargs):
        """
        Update subtask results with feedback_text and feedback_files.
        """
        subtask = self.get_object()

        # Kullanıcı yetkisini kontrol et
        # Assignee or Subtask creator can update the result
        if not subtask.assigned_to or request.user != subtask.assigned_to.user and request.user != subtask.task.task_creator:
            return Response(
                {"detail": "Bu alt görev üzerinde işlem yapmak için yetkiniz yok."}, # This detail message needs to be localized for Az.
                status=status.HTTP_403_FORBIDDEN,
            )

        # Serializer ile gelen veriyi doğrula
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Veriyi işle
        feedback_text = serializer.validated_data.get('feedback_text')
        feedback_files = serializer.validated_data.get('feedback_files')

        if feedback_text:
            subtask.feedback_text = feedback_text

        # Mevcut feedback dosyalarını sil
        if subtask.feedback_files.exists():
            for file in subtask.feedback_files.all():
                file.delete()
            subtask.feedback_files.clear()

        # Yeni feedback dosyalarını ekle
        if feedback_files:
            for file in feedback_files:
                content_type = ContentType.objects.get_for_model(Subtask)
                uploaded_file = File.objects.create(
                    file=file,
                    content_type=content_type,
                    object_id=subtask.id,
                    user=request.user
                )
                subtask.feedback_files.add(uploaded_file)

        subtask.save()

        return Response(
            {
                "detail": "Alt görev sonuçları başarıyla güncellendi.",
                "subtask_id": subtask.id,
                "feedback_text": subtask.feedback_text,
                "feedback_files": [file.file.url for file in subtask.feedback_files.all()]
            },
            status=status.HTTP_200_OK,
        )