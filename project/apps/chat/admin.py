from django.contrib import admin

from .models import TaskMessage, GroupChatRoom, GroupMessage, BannedUser, PrivateChatRoom, PrivateMessage, BlockedUser


class BannedUserInline(admin.TabularInline):
    model = BannedUser
    extra = 0

class GroupMessageInline(admin.TabularInline):
    model = GroupMessage
    extra = 0


@admin.register(GroupChatRoom)
class GroupChatRoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    inlines = [BannedUserInline, GroupMessageInline]


@admin.register(TaskMessage)
class TaskMessageAdmin(admin.ModelAdmin):
    list_display = ('task', 'user', 'message', 'created_at')



class PrivateMessageInline(admin.TabularInline):
    model = PrivateMessage
    extra = 0

class BlockedUserInline(admin.TabularInline):
    model = BlockedUser
    extra = 0

@admin.register(PrivateChatRoom)
class GroupChatRoomAdmin(admin.ModelAdmin):
    list_display = ('user1', 'user2', 'is_active')
    inlines = [PrivateMessageInline, BlockedUserInline]