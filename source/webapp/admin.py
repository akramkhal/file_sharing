from django.contrib import admin

from webapp.models import File


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ['id', 'caption', 'author', 'access', 'created_at', 'downloads']
    list_display_links = ['id', 'caption']
    list_filter = ['access']
    search_fields = ['caption']
    filter_horizontal = ['private_users']
    readonly_fields = ['created_at', 'downloads']
