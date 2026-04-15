from django.contrib import admin
from .models import Conversation, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ['role', 'content', 'tool_name', 'created_at']


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_at', 'updated_at']
    inlines = [MessageInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['role', 'content_preview', 'tool_name', 'created_at']
    list_filter = ['role', 'tool_name']

    def content_preview(self, obj):
        return obj.content[:100]
    content_preview.short_description = 'İçerik'
