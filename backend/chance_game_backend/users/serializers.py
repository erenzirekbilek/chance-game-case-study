from rest_framework import serializers
from .models import User
from django.contrib.auth.password_validation import validate_password

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'age', 'role', 'coin']

    def validate_age(self, value):
        if value < 18:
            raise serializers.ValidationError("18 yaşından küçük kullanıcı kayıt olamaz.")
        return value

    def create(self, validated_data):
        user = User(
            username=validated_data['username'],
            email=validated_data['email'],
            age=validated_data['age'],
            role=validated_data.get('role', 'user'),
        )
        user.set_password(validated_data['password'])  # Şifre hashlenir
        user.save()
        return user
