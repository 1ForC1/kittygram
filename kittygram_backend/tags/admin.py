from django.contrib import admin
from .models import Tag, CatTag

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Отображение тегов в админке"""
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)
    list_filter = ('name',)

@admin.register(CatTag)
class CatTagAdmin(admin.ModelAdmin):
    """Отображение связей кот-тег в админке"""
    list_display = ('id', 'cat', 'tag', 'assigned_at')
    list_filter = ('tag', 'assigned_at')
    search_fields = ('cat__name', 'tag__name')