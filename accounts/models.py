from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Modelo customizado de usuário para o sistema IFBA Notificações.
    Estende o AbstractUser do Django para adicionar tipo de usuário.
    """

    class UserType(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrador/Professor'
        STUDENT = 'STUDENT', 'Aluno'

    user_type = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.STUDENT,
        verbose_name='Tipo de Usuário'
    )

    matricula = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        verbose_name='Matrícula',
        help_text='Matrícula do aluno ou SIAPE do professor'
    )

    telefone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Telefone'
    )

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
        ordering = ['username']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_user_type_display()})"

    def is_admin_user(self):
        """Verifica se o usuário é administrador/professor"""
        return self.user_type == self.UserType.ADMIN

    def is_student_user(self):
        """Verifica se o usuário é aluno"""
        return self.user_type == self.UserType.STUDENT
