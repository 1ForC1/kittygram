from django.contrib.auth import get_user_model
from django.db import models
from tags.models import CatTag


User = get_user_model()


class Achievement(models.Model):
    name = models.CharField(max_length=64)

    def __str__(self):
        return self.name


class Cat(models.Model):
    name = models.CharField(max_length=16)
    color = models.CharField(max_length=16)
    birth_year = models.IntegerField()
    owner = models.ForeignKey(
        User, related_name='cats', 
        on_delete=models.CASCADE
        )
    achievements = models.ManyToManyField(Achievement, through='AchievementCat')
    image = models.ImageField(
        upload_to='cats/images/', 
        null=True,  
        default=None
        )

    def __str__(self):
        return self.name
    
    @property
    def tags(self):
        return [link.tag for link in self.tag_links.select_related('tag')]
    
    def get_similar_cats(self, limit=5):
        """Возвращает котов, у которых есть хотя бы один общий тег"""
        tag_ids = self.tag_links.values_list('tag_id', flat=True)
        if not tag_ids:
            return Cat.objects.none()
        return Cat.objects.filter(
            tag_links__tag_id__in=tag_ids
        ).exclude(pk=self.pk).distinct()[:limit]
    
    class Meta:
        ordering = ['id']


class AchievementCat(models.Model):
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    cat = models.ForeignKey(Cat, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.achievement} {self.cat}'