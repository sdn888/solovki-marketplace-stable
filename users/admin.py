from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


# Убедимся, что регистрируем правильно
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'date_joined')
    list_filter = ('role', 'is_staff', 'is_superuser', 'date_joined')
    list_editable = ('role',)
    search_fields = ('username', 'email', 'first_name', 'last_name')

    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'phone', 'avatar')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'phone', 'avatar')
        }),
    )

    actions = ['make_manager', 'make_user', 'make_admin']

    def make_manager(self, request, queryset):
        updated = queryset.update(role='manager')
        self.message_user(request, f'{updated} пользователей стали менеджерами')

    make_manager.short_description = "Сделать менеджерами"

    def make_user(self, request, queryset):
        updated = queryset.update(role='user')
        self.message_user(request, f'{updated} пользователей стали обычными пользователями')

    make_user.short_description = "Сделать обычными пользователями"

    def make_admin(self, request, queryset):
        updated = queryset.update(role='admin')
        self.message_user(request, f'{updated} пользователей стали администраторами')

    make_admin.short_description = "Сделать администраторами"


# Регистрируем явно
admin.site.register(CustomUser, CustomUserAdmin)
print("CustomUser зарегистрирован в админке")  # Это сообщение увидим при запуске
