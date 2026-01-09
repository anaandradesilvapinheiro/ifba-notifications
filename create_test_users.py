#!/usr/bin/env python
"""
Script para criar usuários de teste no sistema IFBA Notificações.
Execute com: uv run python create_test_users.py
"""

import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ifba_notifications.settings')
django.setup()

from accounts.models import User


def create_test_users():
    """Cria usuários de teste para o sistema."""
    
    print("🔧 Criando usuários de teste...\n")
    
    # Criar superusuário admin
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@ifba.edu.br',
            password='admin123',
            first_name='Administrador',
            last_name='Sistema',
            user_type=User.UserType.ADMIN,
            matricula='ADMIN001'
        )
        print(f"✅ Superusuário criado: {admin.username} (senha: admin123)")
    else:
        print("⚠️  Superusuário 'admin' já existe")
    
    # Criar professor de teste
    if not User.objects.filter(username='professor').exists():
        professor = User.objects.create_user(
            username='professor',
            email='professor@ifba.edu.br',
            password='prof123',
            first_name='João',
            last_name='Silva',
            user_type=User.UserType.ADMIN,
            matricula='SIAPE12345',
            telefone='(71) 98765-4321'
        )
        professor.is_staff = True
        professor.save()
        print(f"✅ Professor criado: {professor.username} (senha: prof123)")
    else:
        print("⚠️  Professor 'professor' já existe")
    
    # Criar aluno de teste
    if not User.objects.filter(username='aluno').exists():
        aluno = User.objects.create_user(
            username='aluno',
            email='aluno@ifba.edu.br',
            password='aluno123',
            first_name='Maria',
            last_name='Santos',
            user_type=User.UserType.STUDENT,
            matricula='20241234567',
            telefone='(71) 91234-5678'
        )
        print(f"✅ Aluno criado: {aluno.username} (senha: aluno123)")
    else:
        print("⚠️  Aluno 'aluno' já existe")
    
    print("\n" + "="*60)
    print("📋 RESUMO DOS USUÁRIOS DE TESTE")
    print("="*60)
    print("\n🔐 ADMINISTRADOR/SUPERUSUÁRIO:")
    print("   Usuário: admin")
    print("   Senha: admin123")
    print("   Tipo: Administrador/Professor")
    print("   Acesso: Painel Administrativo + Django Admin")
    
    print("\n👨‍🏫 PROFESSOR:")
    print("   Usuário: professor")
    print("   Senha: prof123")
    print("   Tipo: Administrador/Professor")
    print("   Acesso: Painel Administrativo")
    
    print("\n👨‍🎓 ALUNO:")
    print("   Usuário: aluno")
    print("   Senha: aluno123")
    print("   Tipo: Aluno")
    print("   Acesso: Portal do Aluno")
    
    print("\n" + "="*60)
    print("✨ Usuários criados com sucesso!")
    print("🚀 Execute: uv run python manage.py runserver")
    print("🌐 Acesse: http://localhost:8000")
    print("="*60 + "\n")


if __name__ == '__main__':
    create_test_users()

