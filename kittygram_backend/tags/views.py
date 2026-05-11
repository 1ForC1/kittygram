from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.shortcuts import get_object_or_404
from django_filters import rest_framework as filters

from .models import Tag, CatTag
from .serializers import TagSerializer, AssignTagSerializer, CatWithTagsSerializer
from .permissions import IsAdminOrReadOnly
from cats.models import Cat


class TagViewSet(viewsets.ModelViewSet):
    """CRUD для тегов (только админ может менять)"""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['name']


class CatTagViewSet(viewsets.GenericViewSet):
    """Действия, связанные с назначением тегов котам и похожими котами"""
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    queryset = Cat.objects.all()
    serializer_class = AssignTagSerializer

    @action(detail=True, methods=['post'], url_path='assign-tag')
    def assign_tag(self, request, pk=None):
        """Кастомное действие: назначить тег коту (POST /cats/{id}/assign-tag/)"""
        cat = get_object_or_404(Cat, pk=pk)
        
        serializer = AssignTagSerializer(data=request.data, context={'cat': cat})
        serializer.is_valid(raise_exception=True)
        tag_id = serializer.validated_data['tag_id']
        tag = get_object_or_404(Tag, pk=tag_id)
        
        if CatTag.objects.filter(cat=cat, tag=tag).exists():
            return Response({'detail': 'Тег уже назначен этому коту'},
                            status=status.HTTP_400_BAD_REQUEST)
        
        CatTag.objects.create(cat=cat, tag=tag)
        return Response({'status': 'тег назначен'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], url_path='similar')
    def similar_cats(self, request, pk=None):
        """Кастомное действие: вернуть похожих котов (по общим тегам)"""
        cat = get_object_or_404(Cat, pk=pk)
        similar = cat.get_similar_cats(limit=10)
        serializer = CatWithTagsSerializer(similar, many=True)
        return Response(serializer.data)


class StandardPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class CatFilter(filters.FilterSet):
    tags = filters.ModelMultipleChoiceFilter(
        field_name='tag_links__tag__name',
        to_field_name='name',
        queryset=Tag.objects.all(),
        conjoined=False,
        label='Теги (имя)'
    )
    
    class Meta:
        model = Cat
        fields = ['tags']


class FilteredCatViewSet(viewsets.ReadOnlyModelViewSet):
    """Эндпоинт /api/cats_with_tags/ для фильтрации котов по тегам"""
    queryset = Cat.objects.prefetch_related('tag_links__tag')
    serializer_class = CatWithTagsSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = CatFilter
    pagination_class = StandardPagination
    permission_classes = [permissions.AllowAny]