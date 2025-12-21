from django.urls import path
from .views import (
    SignupView, LoginView, 
    AdminStatsView, AdminUserManagementView, AdminTransactionView,
    UserDetailView  # ← Ekle
)

urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('me/', UserDetailView.as_view(), name='user-me'),  # ← EKLE
    path('stats/', AdminStatsView.as_view(), name='admin-stats'),
    path('list/', AdminUserManagementView.as_view(), name='admin-user-list'),
    path('user-detail/<int:pk>/', AdminUserManagementView.as_view(), name='admin-user-detail'),
    path('transactions/', AdminTransactionView.as_view(), name='admin-transactions'),
]