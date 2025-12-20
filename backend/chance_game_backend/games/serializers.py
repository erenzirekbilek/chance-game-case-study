from rest_framework import serializers
from .models import BetLevel

class BetLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetLevel
        fields = '__all__'