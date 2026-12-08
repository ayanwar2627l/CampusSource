from django.contrib import admin
from .models import Resource


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'resource_type', 'location', 'capacity', 'is_available')
    list_filter = ('resource_type', 'is_available')
    search_fields = ('name', 'location', 'description')
