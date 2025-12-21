from django.db import models
from django.conf import settings


class BetLevel(models.Model):
    level_name = models.CharField(max_length=100)
    min_bet = models.IntegerField(default=0)
    max_bet = models.IntegerField(default=0)
    bet_step = models.IntegerField(default=1)
    required_balance = models.IntegerField(default=0)

    def __str__(self):
        return self.level_name


class Room(models.Model):
    STATUS_CHOICES = (
        ('waiting', 'Waiting'),
        ('playing', 'Playing'),
        ('finished', 'Finished'),
    )

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_rooms',
        null=True,
        blank=True
    )

    name = models.CharField(max_length=50)
    max_players = models.IntegerField()

    bet_level = models.ForeignKey(
        BetLevel,
        related_name='rooms',
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='waiting'
    )

    users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='rooms',
        blank=True
    )

    def __str__(self):
        return self.name