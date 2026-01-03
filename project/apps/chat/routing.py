from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path('ws/group_chat/<int:room_id>/', consumers.GroupChatConsumer.as_asgi()),    
    path('ws/private_chat/<int:user_id>/', consumers.PrivateChatConsumer.as_asgi()),    
    path('ws/task_chat/<int:task_id>/', consumers.TaskChatConsumer.as_asgi()),
    path('ws/chat_list/', consumers.ChatListConsumer.as_asgi()),
    path('ws/chat_list/<str:chat_type>/', consumers.ChatListConsumer.as_asgi()),
]
