from django.db import models
from django.contrib.auth.models import User


class Circle(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_circles'
    )
    members = models.ManyToManyField(
        User,
        related_name='joined_circles',
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
