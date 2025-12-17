from django.db import models
from django.contrib.auth.models import User as AuthUser
from django.utils import timezone

class User(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField()

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(AuthUser, related_name='created_users', on_delete=models.SET_NULL, null=True, blank=True)
    updated_by = models.ForeignKey(AuthUser, related_name='updated_users', on_delete=models.SET_NULL, null=True, blank=True)
