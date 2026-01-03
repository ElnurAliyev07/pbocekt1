from django.urls import path, re_path
from django.contrib.auth import views as auth_views

from rest_framework_simplejwt.views import TokenVerifyView


from drf_spectacular.utils import extend_schema, extend_schema_view


from .views import (
    RegisterAPIView,
    VerifyOTPView,
    ResendOtpView,
    UserRetrieveUpdateDestroyAPIView,
    PasswordResetAPIView,
    LogoutAPIView,
    LogoutAllDevicesAPIView,
    CurrentUserView,
    CustomTokenObtainPairView,
    CustomTokenRefreshView
)
from .viewList.google_auth import GoogleLoginAPIView

urlpatterns = [
    path('google/login/', GoogleLoginAPIView.as_view(), name='google-login'),
    path('register/', RegisterAPIView.as_view(), name='register-api'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-api'),
    path('resend-otp/', ResendOtpView.as_view(), name='resend-otp-api'),
    path(
    'login/',
        extend_schema_view(
            post=extend_schema(
                tags=['Authentication'],
                summary="User login",
            )
        )(CustomTokenObtainPairView.as_view()),
        name='token_obtain_pair'
    ),
    path(
        'refresh/',
        extend_schema_view(
            post=extend_schema(
                tags=['Authentication'],
                summary="Token refresh",
            )
        )(CustomTokenRefreshView.as_view()),
        name='token_refresh'
    ),
    path(
        'verify/',
        extend_schema_view(
            post=extend_schema(
                tags=['Authentication'],
                summary="Token verify",
            )
        )(TokenVerifyView.as_view()),
        name='token_verify'
    ),
    path('me/', CurrentUserView.as_view(), name='current-user'),
    path('password_reset/', PasswordResetAPIView.as_view(), name='password_reset_api'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('logout_all/', LogoutAllDevicesAPIView.as_view(), name='logout_all_devices'),
    
    path('<int:pk>/', UserRetrieveUpdateDestroyAPIView.as_view(), name='user_update_destroy'),

]