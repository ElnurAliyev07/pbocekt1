from channels.middleware import BaseMiddleware
from rest_framework_simplejwt.tokens import AccessToken
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from urllib.parse import parse_qs

User = get_user_model()

class JWTAuthMiddleware(BaseMiddleware):

    async def __call__(self, scope, receive, send):
        token = self.get_token_from_query_string(scope)
        
        if token:
            user = await self.get_user_from_token(token)
            if user:
                scope['user'] = user
            else:
                scope['error'] = 'Invalid token'
        else:
            scope['error'] = 'Provide an auth token'
        return await super().__call__(scope, receive, send)

    def get_token_from_query_string(self, scope):
        query_string = scope.get("query_string", b"").decode("utf-8")
        params = parse_qs(query_string)
        return params.get("token", [None])[0]  # "token" parametresini al

    @database_sync_to_async
    def get_user_from_token(self, token):
        try:
            access_token = AccessToken(token)
            user_id = access_token['user_id']
            return User.objects.get(id=user_id)  # `User` modelinden kullanıcıyı getir
        except Exception:
            return None
