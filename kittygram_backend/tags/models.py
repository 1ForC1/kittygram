from django.db import models
from django.core.validators import MinLengthValidator, RegexValidator

class Tag(models.Model):
    name = models.CharField(
        max_length=50,
        unique=True,
        validators=[
            MinLengthValidator(2),
            RegexValidator(r'^[a-zA-Zа-яА-Я0-9\-]+$', 'Только буквы, цифры и дефис')
        ]
    )
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['id']

class CatTag(models.Model):
    """Связь кота с тегом (позволяет хранить дату назначения)"""
    cat = models.ForeignKey('cats.Cat', on_delete=models.CASCADE, related_name='tag_links')
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name='cat_links')
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cat', 'tag')

    def __str__(self):
        return f'{self.cat.name} -> {self.tag.name}'