from django.shortcuts import get_object_or_404
from django.contrib.contenttypes.models import ContentType
from django.core.mail import send_mail
from django.conf import settings

from rest_framework.generics import (
    ListCreateAPIView, 
    RetrieveUpdateDestroyAPIView,
    RetrieveUpdateAPIView,
    UpdateAPIView
)
from rest_framework.views import APIView

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import  permissions, filters, status
from rest_framework.response import Response

from drf_spectacular.utils import extend_schema

from apps.workspace.models import Task
from apps.reserve.models.post import Post, PlatformSpecificSchedule # Added for social media task logic

from apps.documents.models import File

from utils.api.mixins.response import CustomResponseMixin
from utils.api.pagination.page_number_pagination import CustomPageNumberPagination

from ..serializers.task import  TaskPostSerializer, TaskListSerializer, TaskCompletedSerializer, TaskRejectSerializer, TaskCompleteSerializer, SocialMediaTaskCompletionSerializer # Added new serializer
from ..filters.task import TaskFilter

from apps.notifications.utils import should_notify_user
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from django.utils.translation import gettext_lazy as _



        
@extend_schema(tags=['Tasks'])
class TaskListCreateAPIView(ListCreateAPIView):
    serializer_class = TaskListSerializer
    queryset = Task.objects.all()  # Superusers can see all tasks
    pagination_class = CustomPageNumberPagination
    permission_classes = [permissions.IsAuthenticated]  # Ensure the user is authenticated
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = TaskFilter

    search_fields = ['title', ]

    def get_queryset(self):
        user = self.request.user

        # By default, filter tasks by the authenticated user's assignments
        if user.is_superuser:
            queryset = Task.objects.all()  # Superusers can see all tasks
        else:
            queryset = Task.objects.filter(assigned_members__user=user)

        # Allow further filtering using TaskFilter (project, user, etc.)
        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TaskPostSerializer
        return TaskListSerializer

    def perform_create(self, serializer):
        task = serializer.save()  # Görevi oluştur

        # Eğer task_assigner alanı geldiyse, ona bildirim gönder
        task_assigner = getattr(task, 'task_assigner', None)
        task_creator = getattr(task, 'task_creator', None)
        if task_assigner:
            create_notification(
                    recipient=task_assigner,
                    notification_type_code=NotificationType.TASK_ASSIGNED,
                    title=_("Tapşırığa əlavə edildiniz"),
                    message=_(f"{task_creator.get_full_name()} sizi tapşırığa əlavə etdi: {task.title}"),
                    sender=self.request.user,
                    workspace=task.project.workspace,
                    content_object=task,
                )
    
    
    
    
@extend_schema(tags=['Tasks'])
class TaskRetriveUpdateDestroyAPIView(CustomResponseMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = TaskPostSerializer
    queryset = Task.objects.all()

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return TaskPostSerializer
        elif self.request.method == 'POST':
            return TaskPostSerializer
        return TaskListSerializer


@extend_schema(tags=['Tasks'])
class TaskStartAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """
        Start a task by changing its status to 'in_progress'.
        Only the assigned user can start the subtask.
        """
        # Subtask objesini getir veya 404 döndür
        task = get_object_or_404(Task, pk=pk)

        # ⚠️ Subtask zaten tamamlandıysa, başlatılamaz
        if task.status == 'completed':
            return Response(
                {"detail": "Bu task artıq tamamlanıb və başladılması mümkün deyil."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        # if subtask.subtask_status == 'pending':
        #     return Response(
        #         {"detail": "Task gözləmədədir. Bu taskın başlaması üçün `must be done` statusunda olmalıdır"},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )
        # ⚠️ Subtask daha önceden başlatılmışsa tekrar başlatılamaz
        if task.status == 'in_progress':
            return Response(
                {"detail": "Bu subtask artıq başlatılıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 🔐 Kullanıcı bu subtask üzerinde işlem yapma yetkisine sahip mi?
        if not task.task_assigner and request.user != task.task_assigner and request.user !=task.task_creator:
            print(task.task_assigner, request.user, task.task_creator)
            return Response(
                {"detail": "Bu taskda əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # 🟢 Subtask durumunu 'in_progress' olarak güncelle
        task.status = 'in_progress'
        task.save()

        return Response(
            {
                "detail": "Task uğurla başlandı.",
                "task_status": task.status,
                "task_id": task.id,
                # "assigned_to": task.assigned_to.user.username if subtask.assigned_to else None,
            },
            status=status.HTTP_200_OK,
        )

@extend_schema(tags=['Tasks'])
class TaskCompletedAPIView(RetrieveUpdateAPIView):
    serializer_class = TaskCompletedSerializer
    queryset = Task.objects.all()


@extend_schema(tags=['Tasks'])
class TaskCompleteAPIView(UpdateAPIView):
    queryset = Task.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    serializer_class = TaskCompleteSerializer

    def update(self, request, *args, **kwargs):
        """
        Mark a subtask as completed if feedback_text or feedback_files are provided in the request.
        """
        
        task = self.get_object()


        if task.status == 'completed':
            return Response(
                {"detail": "Bu task artıq tamamlanıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Kullanıcı yetkisini kontrol et
        if not task.task_assigner and request.user != task.task_assigner and request.user !=task.task_creator:
            return Response(
                {"detail": "Bu task üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Serializer ile gelen veriyi doğrula
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Veriyi işle
        feedback_text = serializer.validated_data.get('feedback_text')
        feedback_files = serializer.validated_data.get('feedback_files')

        if feedback_text:
            task.feedback_text = feedback_text

        # Mevcut feedback dosyalarını sil
        if task.feedback_files.exists():
            for file in task.feedback_files.all():
                file.delete()
            task.feedback_files.clear()

        # Yeni feedback dosyalarını ekle
        if feedback_files:
            for file in feedback_files:
                content_type = ContentType.objects.get_for_model(Task)
                uploaded_file = File.objects.create(
                    file=file, 
                    content_type=content_type, 
                    object_id=task.id, 
                    user=request.user
                )
                task.feedback_files.add(uploaded_file)

        # Subtask'ı tamamla
        task.status = 'completed'
        task.completed = True
        task.save()

        return Response(
            {
                "detail": "Task uğurla tamamlandı.",
                "task_status": task.status,
                "completed": task.completed,
                "task_id": task.id,
            },
            status=status.HTTP_200_OK,
        )
        

@extend_schema(tags=['Tasks'])
class SocialMediaTaskCompleteAPIView(UpdateAPIView):
    queryset = Task.objects.filter(is_social_media_task=True)
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    serializer_class = SocialMediaTaskCompletionSerializer

    def update(self, request, *args, **kwargs):
        task = self.get_object()

        if task.status == 'completed':
            return Response(
                {"detail": "Bu sosial media taskı artıq tamamlanıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # User permission check (adjust if task_assigner can be None)
        if task.task_assigner and request.user != task.task_assigner and request.user != task.task_creator:
            return Response(
                {"detail": "Bu task üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )
        elif not task.task_assigner and request.user != task.task_creator: # If no assigner, only creator can complete
             return Response(
                {"detail": "Bu task üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            # Ensure the task is linked to a Post object
            if not hasattr(task, 'post') or not task.post:
                 return Response(
                    {"detail": "Bu task ilə əlaqəli sosial media postu tapılmadı."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            post = task.post
        except AttributeError: # Should be caught by hasattr check, but as a safeguard
            return Response(
                {"detail": "Task modelində 'post' əlaqəsi düzgün qurulmayıb."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        if not post.platform_schedules.exists():
            return Response(
                {"detail": "Bu posta aid heç bir platform zamanlaması tapılmadı."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        
        validated_data = serializer.validated_data 

        post = validated_data.get('post')

        serializer.save()


        

        all_schedules_terminal = True
        # Define terminal statuses (non-active ones)
        terminal_statuses = [PlatformSpecificSchedule.PUBLISHED, PlatformSpecificSchedule.CANCELLED, PlatformSpecificSchedule.FAILED_PERMANENTLY]
        
        # for schedule in post.platform_schedules.all():
        #     if schedule.status not in terminal_statuses:
        #         all_schedules_terminal = False
        #         break
        
        if all_schedules_terminal:
            task.status = 'completed'
            task.completed = True
            task.save()
            return Response(
                {
                    "detail": "Sosial media taskı uğurla tamamlandı.",
                    "task_status": task.status,
                    "completed": task.completed,
                    "task_id": task.id,
                },
                status=status.HTTP_200_OK,
            )
        else:
            # Provide more specific feedback if possible
            pending_schedules = post.platform_schedules.exclude(status__in=terminal_statuses).values_list('platform', 'status')
            pending_details = [f"{s[0]}: {s[1]}" for s in pending_schedules]
            return Response(
                {"detail": f"Posta aid bütün platform zamanlamaları tamamlanmayıb. Gözləyən statuslar: {', '.join(pending_details)}. Task hələ tamamlanmayıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )



@extend_schema(tags=['Tasks'])
class SocialMediaTaskResultUpdateAPIView(UpdateAPIView):
    queryset = Task.objects.filter(is_social_media_task=True)
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    serializer_class = SocialMediaTaskCompletionSerializer

    def update(self, request, *args, **kwargs):
        task = self.get_object()

       

        # User permission check (adjust if task_assigner can be None)
        if task.task_assigner and request.user != task.task_assigner and request.user != task.task_creator:
            return Response(
                {"detail": "Bu task üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )
        elif not task.task_assigner and request.user != task.task_creator: # If no assigner, only creator can complete
             return Response(
                {"detail": "Bu task üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            # Ensure the task is linked to a Post object
            if not hasattr(task, 'post') or not task.post:
                 return Response(
                    {"detail": "Bu task ilə əlaqəli sosial media postu tapılmadı."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            post = task.post
        except AttributeError: # Should be caught by hasattr check, but as a safeguard
            return Response(
                {"detail": "Task modelində 'post' əlaqəsi düzgün qurulmayıb."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        if not post.platform_schedules.exists():
            return Response(
                {"detail": "Bu posta aid heç bir platform zamanlaması tapılmadı."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        
        validated_data = serializer.validated_data 

        post = validated_data.get('post')

        serializer.save()


        

        all_schedules_terminal = True
        # Define terminal statuses (non-active ones)
        terminal_statuses = [PlatformSpecificSchedule.PUBLISHED, PlatformSpecificSchedule.CANCELLED, PlatformSpecificSchedule.FAILED_PERMANENTLY]
        
        # for schedule in post.platform_schedules.all():
        #     if schedule.status not in terminal_statuses:
        #         all_schedules_terminal = False
        #         break
        
        if all_schedules_terminal:
            task.save()
            return Response(
                {
                    "detail": "Sosial media taskı uğurla tamamlandı.",
                    "task_status": task.status,
                    "completed": task.completed,
                    "task_id": task.id,
                },
                status=status.HTTP_200_OK,
            )
        else:
            # Provide more specific feedback if possible
            pending_schedules = post.platform_schedules.exclude(status__in=terminal_statuses).values_list('platform', 'status')
            pending_details = [f"{s[0]}: {s[1]}" for s in pending_schedules]
            return Response(
                {"detail": f"Posta aid bütün platform zamanlamaları tamamlanmayıb. Gözləyən statuslar: {', '.join(pending_details)}. Task hələ tamamlanmayıb."},
                status=status.HTTP_400_BAD_REQUEST,
            )



@extend_schema(tags=['Tasks'])
class TaskAcceptAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """
        Accept a task by changing its status to 'accepted'.
        Only the subtask checker can accept the subtask.
        """
        task = get_object_or_404(Task, pk=pk)

        # Subtask yalnızca tamamlanmışsa kabul edilebilir
        # if task.status != 'completed':
        #     return Response(
        #         {"detail": "Task yalnızca tamamlandıktan sonra qəbul edilə bilər."},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )

        # Yalnız `subtask_checker` subtask'ı qəbul edə bilər
        
        # if not subtask.subtask_checker or request.user != subtask.subtask_checker:
        #     return Response(
        #         {"detail": "Bu subtask-ı qəbul etmək üçün icazəniz yoxdur."},
        #         status=status.HTTP_403_FORBIDDEN,
        #     )

        # Durumu 'accepted' olarak güncelle
        task.status = 'accepted'
        task.completed = True
        if task.planning_post:
            task.planning_post.status = 'scheduled'
            task.planning_post.save()
            
            if hasattr(task, 'post'):
                task.post.planning_post = task.planning_post
                task.post.save()

        task.save()

        return Response(
            {
                "detail": "Task uğurla qəbul edildi.",
                "task_status": task.status,
            },
            status=status.HTTP_200_OK,
        )
        
@extend_schema(tags=['Tasks'])
# class SubtaskRejectAPIView(CreateAPIView):
class TaskRejectAPIView(UpdateAPIView):
    queryset = Task.objects.all()  # Subtask modelinden tüm verileri al
    serializer_class = TaskRejectSerializer  # Kullanılacak serializer sınıfı
    lookup_field = 'pk'  # API'de kullanılacak URL parametresi (primary key)

    def update(self, request, *args, **kwargs):
        # Subtask'ı almak için mevcut URL'deki 'pk' değerini kullanıyoruz
        instance = self.get_object()
        
        # İlgili serializer'ı alıyoruz ve veriyle güncelliyoruz
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        
        # Serializer'ın doğrulama işlemi
        if serializer.is_valid():
            # Eğer doğrulama başarılı ise, kaydetme işlemi yapılıyor
            self.perform_update(serializer)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        # Eğer doğrulama başarısız ise hata döndürülüyor
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def perform_update(self, serializer):
        # Güncelleme işlemi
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


@extend_schema(tags=['Tasks'])
class TaskResultUpdateAPIView(UpdateAPIView):
    queryset = Task.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    serializer_class = TaskCompleteSerializer

    def update(self, request, *args, **kwargs):
        """
        Update task results with feedback_text and feedback_files.
        """
        task = self.get_object()

        # Kullanıcı yetkisini kontrol et
        if not task.task_assigner and request.user != task.task_assigner and request.user != task.task_creator:
            return Response(
                {"detail": "Bu task üzərində əməliyyat etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Serializer ile gelen veriyi doğrula
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Veriyi işle
        feedback_text = serializer.validated_data.get('feedback_text')
        feedback_files = serializer.validated_data.get('feedback_files')

        if feedback_text:
            task.feedback_text = feedback_text

        # Mevcut feedback dosyalarını sil
        if task.feedback_files.exists():
            for file in task.feedback_files.all():
                file.delete()
            task.feedback_files.clear()

        # Yeni feedback dosyalarını ekle
        if feedback_files:
            for file in feedback_files:
                content_type = ContentType.objects.get_for_model(Task)
                uploaded_file = File.objects.create(
                    file=file, 
                    content_type=content_type, 
                    object_id=task.id, 
                    user=request.user
                )
                task.feedback_files.add(uploaded_file)

        task.save()

        return Response(
            {
                "detail": "Task nəticələri uğurla yeniləndi.",
                "task_id": task.id,
                "feedback_text": task.feedback_text,
                "feedback_files": [file.file.url for file in task.feedback_files.all()]
            },
            status=status.HTTP_200_OK,
        )

@extend_schema(tags=['Tasks'])
class TaskCancelledAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """
        Cancel a task by changing its status to 'cancelled'.
        Only the task creator or task assigner can cancel the task.
        """
        task = get_object_or_404(Task, pk=pk)

        # Task zaten iptal edilmişse tekrar iptal edilemez
        if task.status == 'cancelled':
            return Response(
                {"detail": "Bu task artıq ləğv edilib."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Kullanıcı yetkisini kontrol et
        if request.user != task.task_assigner and request.user != task.task_creator:
            return Response(
                {"detail": "Bu taskı ləğv etmək üçün icazəniz yoxdur."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Task'ı iptal et
        task.status = 'cancelled'
        task.save()

        # Tüm assignerlere bildirim gönder
        assigners = task.assigned_members.all()
        notification_subject = f"Task Ləğv Edildi: {task.title}"
        notification_message = (
            f"Salam,\n\n"
            f"'{task.title}' adlı task ləğv edildi.\n"
            f"Ləğv edən: {request.user.get_full_name() or request.user.username}\n"
            f"Tarix: {task.updated}\n\n"
            f"Hörmətlərlə,\n"
            f"Proje İdarəetmə Sistemi"
        )
        from_email = settings.DEFAULT_FROM_EMAIL

        # Her bir assigner için bildirim gönder
        for assigner in assigners:
            if assigner.user.email:
                send_mail(
                    notification_subject,
                    notification_message,
                    from_email,
                    [assigner.user.email],
                    fail_silently=True
                )

        return Response(
            {
                "detail": "Task uğurla ləğv edildi.",
                "task_status": task.status,
                "task_id": task.id,
                "notified_users": [assigner.user.email for assigner in assigners if assigner.user.email]
            },
            status=status.HTTP_200_OK,
        )

