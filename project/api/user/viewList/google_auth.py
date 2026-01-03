import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from api.user.serializers import UserDetailSerializer

User = get_user_model()


class GoogleLoginAPIView(APIView):
    def post(self, request):
        access_token = request.data.get("access_token")
        if not access_token:
            return Response({"error": "Access token is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Google UserInfo API'yi çağır
            response = requests.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            print(response)
            if response.status_code != 200:
                return Response({"error": "Failed to fetch user info from Google."}, status=response.status_code)

            userinfo = response.json()

            # Kullanıcı bilgilerini al
            email = userinfo.get("email")
            first_name = userinfo.get("given_name", "")
            last_name = userinfo.get("family_name", "")

            if not email:
                return Response({"error": "Email is required."}, status=status.HTTP_400_BAD_REQUEST)

            # Kullanıcıyı kontrol et veya oluştur
            user, created = User.objects.get_or_create(email=email, defaults={
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "is_verified": True,
            })

            # Kullanıcıya JWT token döndür
            refresh = RefreshToken.for_user(user)
            return Response({
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "user": UserDetailSerializer(user, context={'request': request}).data
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
