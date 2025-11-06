from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('user', 'Пользователь'),
        ('manager', 'Менеджер'),
        ('admin', 'Администратор'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user',
        verbose_name="Роль"
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Телефон"
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name="Аватар"
    )

    def is_manager(self):
        return self.role in ['manager', 'admin']

    def is_admin(self):
        return self.role == 'admin'

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def save(self, *args, **kwargs):
        # Автоматически назначаем is_staff для менеджеров и админов
        if self.role in ['manager', 'admin']:
            self.is_staff = True
        super().save(*args, **kwargs)


# Сигнал для автоматического назначения групп
@receiver(post_save, sender=CustomUser)
def assign_user_group(sender, instance, created, **kwargs):
    from django.contrib.auth.models import Group

    # Удаляем из всех групп сначала
    instance.groups.clear()

    # Добавляем в соответствующие группы
    if instance.role == 'manager':
        group, created = Group.objects.get_or_create(name='Managers')
        instance.groups.add(group)
    elif instance.role == 'admin':
        group, created = Group.objects.get_or_create(name='Admins')
        instance.groups.add(group)

