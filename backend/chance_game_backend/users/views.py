from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import UserSerializer
from .models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Sum

# 1. Kayıt Görünümü
class SignupView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Kayıt başarılı"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 2. Giriş Görünümü
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "username": user.username,
                "coin": user.coin,
                "role": user.role
            })
        return Response({"error": "Kullanıcı adı veya şifre yanlış"}, status=status.HTTP_401_UNAUTHORIZED)

# 3. İstatistik Görünümü
class AdminStatsView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get(self, request):
        stats = {
            "totalUsers": User.objects.count(),
            "activeGames": 0,
            "totalCoins": User.objects.aggregate(Sum('coin'))['coin__sum'] or 0
        }
        return Response(stats)

# 4. Kullanıcı Yönetimi (Liste, Güncelleme, Silme)
class AdminUserManagementView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get(self, request):
        search = request.query_params.get('search', None)
        if search:
            users = User.objects.filter(username__icontains=search)
        else:
            users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

    def patch(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            serializer = UserSerializer(user, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({"error": "Kullanıcı bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except User.DoesNotExist:
            return Response({"error": "Kullanıcı bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

# 5. İşlem Geçmişi
class AdminTransactionView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get(self, request):
        return Response([])