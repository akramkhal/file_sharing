from django.contrib import admin

from webapp.models import File


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ['id', 'caption', 'author', 'created_at', 'downloads']
    list_display_links = ['id', 'caption']
    search_fields = ['caption']
    readonly_fields = ['created_at', 'downloads']
