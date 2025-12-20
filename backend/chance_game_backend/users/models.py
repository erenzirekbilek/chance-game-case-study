from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('admin', 'Admin'),
    )
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    coin = models.IntegerField(default=1000)  # Her kullanıcı 1000 coin ile başlar

    REQUIRED_FIELDS = ['email', 'age']

    def __str__(self):
        return self.username
