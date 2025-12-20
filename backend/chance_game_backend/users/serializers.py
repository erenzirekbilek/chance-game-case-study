from rest_framework import serializers
from .models import User, Transaction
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
    
# --- YENİ EKLENEN KISIM BURASI ---
# React tarafında "Hesap Hareketleri" tablosunu basmak için bu serializer'ı kullanacağız
class TransactionSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username') # User ID yerine direkt isim görsek daha iyi olur

    class Meta:
        model = Transaction
        fields = [
            'id', 'username', 'user', 'amount', 'transaction_type', 
            'old_balance', 'new_balance', 'description', 'created_at'
        ]