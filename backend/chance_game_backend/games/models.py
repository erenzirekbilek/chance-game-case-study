from django.db import models

class BetLevel(models.Model):
    level_name = models.CharField(max_length=100)
    min_bet = models.IntegerField(default=0)
    max_bet = models.IntegerField(default=0)
    bet_step = models.IntegerField(default=1)  # Bahis artış kademesi
    required_balance = models.IntegerField(default=0)

    def __str__(self):
        return self.level_name