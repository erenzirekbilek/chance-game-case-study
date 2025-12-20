from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings # Ayarlardan User modelini çekmek için gerekli

class User(AbstractUser):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('admin', 'Admin'),
    )
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    coin = models.IntegerField(default=1000)

    REQUIRED_FIELDS = ['email', 'age']

    def __str__(self):
        return self.username

# Transaction sınıfını sadece bir kez ve importlar dışarıda olacak şekilde yazıyoruz
class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('bet', 'Bahis'),
        ('win', 'Kazanç'),
        ('bonus', 'Bonus/Admin'),
        ('deposit', 'Para Yatırma'),
        ('withdraw', 'Para Çekme'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='transactions'
    )
    amount = models.IntegerField()  
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    old_balance = models.IntegerField() 
    new_balance = models.IntegerField() 
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} ({self.amount})"