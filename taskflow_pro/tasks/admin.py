from django.contrib import admin
from .models import Project, Task, Comment, Activity

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "description",
    )
    list_filter = (
        "owner",
        "created_at",
    )
    raw_id_fields = (
        "owner",
        "members",
    )

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "project",
        "status",
        "priority",
        "due_date",
        "assignee",
        "created_by",
        "created_at",
    )
    list_filter = (
        "status",
        "priority",
        "project",
        "assignee",
        "created_by",
        "created_at",
    )
    search_fields = (
        "title",
        "description",
    )
    raw_id_fields = (
        "project",
        "assignee",
        "created_by",
    )
    date_hierarchy = "created_at"

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "task",
        "user",
        "created_at",
    )
    list_filter = (
        "user",
        "created_at",
    )
    search_fields = (
        "content",
    )
    raw_id_fields = (
        "task",
        "user",
    )

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "action",
        "task",
        "project",
        "timestamp",
    )
    list_filter = (
        "user",
        "timestamp",
    )
    search_fields = (
        "action",
    )
    raw_id_fields = (
        "user",
        "task",
        "project",
    )

from .models import Attachment, Notification

@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = (
        "filename",
        "task",
        "uploaded_by",
        "uploaded_at",
    )
    list_filter = (
        "uploaded_by",
        "uploaded_at",
    )
    search_fields = (
        "filename",
    )
    raw_id_fields = (
        "task",
        "uploaded_by",
    )

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "message",
        "is_read",
        "created_at",
    )
    list_filter = (
        "is_read",
        "created_at",
    )
    search_fields = (
        "message",
    )
    raw_id_fields = (
        "user",
    )
