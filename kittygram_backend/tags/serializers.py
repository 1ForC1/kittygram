from rest_framework import serializers
from .models import Tag, CatTag
from cats.models import Cat

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'description']

class AssignTagSerializer(serializers.Serializer):
    """Для кастомного действия назначения тега коту"""
    tag_id = serializers.IntegerField()

    def validate_tag_id(self, value):
        if not Tag.objects.filter(id=value).exists():
            raise serializers.ValidationError("Тег не существует")
        return value
    
    def validate(self, data):
        cat = self.context.get('cat')
        if cat is None:
            return data
        
        if cat.tag_links.count() >= 5:
            raise serializers.ValidationError("У кота не может быть больше 5 тегов")
        
        return data

class CatWithTagsSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    
    class Meta:
        model = Cat
        fields = ['id', 'name', 'color', 'birth_year', 'tags']