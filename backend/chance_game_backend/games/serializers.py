from rest_framework import serializers
from users.serializers import UserSerializer
from .models import BetLevel, Room


class BetLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = BetLevel
        fields = '__all__'


class RoomSerializer(serializers.ModelSerializer):
    users = UserSerializer(many=True, read_only=True)
    creator = UserSerializer(read_only=True)

    # WRITE için id, READ için detay
    bet_level_id = serializers.PrimaryKeyRelatedField(
        queryset=BetLevel.objects.all(),
        source='bet_level',
        write_only=True
    )

    bet_level = BetLevelSerializer(read_only=True)

    class Meta:
        model = Room
        fields = [
            'id',
            'name',
            'max_players',
            'status',
            'creator',
            'bet_level',
            'bet_level_id',
            'users'
        ]
        read_only_fields = ['status', 'users', 'creator']
