from django.contrib import admin
from .models import Conversation, ConversationMessage ,Medicine,Order


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('conversation_id', 'user', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('conversation_id', 'user__email', 'user__first_name')
    ordering = ('-created_at',)


@admin.register(ConversationMessage)
class ConversationMessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'message_type', 'message_preview', 'created_at')
    list_filter = ('message_type', 'created_at')
    search_fields = ('conversation__conversation_id', 'message')
    ordering = ('-created_at',)
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message Preview'


admin.site.register(Medicine)
admin.site.register(Order)