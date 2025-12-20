# backend/users/admin.py
from django.contrib import admin
from .models import User # Kendi User modelini import et

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    # Admin panelinde hangi sütunları göreceğini belirle
    list_display = ('username', 'email', 'role', 'is_staff', 'coin')
    # Hangi alanların düzenlenebilir olacağını belirle
    list_editable = ('role', 'coin', 'is_staff')
    # Arama yapılacak alanlar
    search_fields = ('username', 'email')