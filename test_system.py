#!/usr/bin/env python
"""
Script para testar o sistema de notificações do IFBA.
Verifica se todas as views, templates e modelos estão funcionando corretamente.
"""
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ifba_notifications.settings')
django.setup()

from django.contrib.auth import get_user_model
from notifications.models import Grupo, Notificacao, Inscricao, Anexo, LeituraNotificacao

User = get_user_model()

def test_models():
    """Testa se os modelos estão funcionando"""
    print("=" * 60)
    print("TESTANDO MODELOS")
    print("=" * 60)
    
    # Contar registros
    total_users = User.objects.count()
    total_grupos = Grupo.objects.count()
    total_notificacoes = Notificacao.objects.count()
    total_inscricoes = Inscricao.objects.count()
    
    print(f"✓ Usuários cadastrados: {total_users}")
    print(f"✓ Grupos cadastrados: {total_grupos}")
    print(f"✓ Notificações cadastradas: {total_notificacoes}")
    print(f"✓ Inscrições ativas: {total_inscricoes}")
    
    # Verificar usuários de teste
    try:
        admin = User.objects.get(username='admin')
        print(f"✓ Usuário admin encontrado: {admin.get_full_name()}")
    except User.DoesNotExist:
        print("✗ Usuário admin não encontrado")
    
    try:
        professor = User.objects.get(username='professor')
        print(f"✓ Usuário professor encontrado: {professor.get_full_name()}")
    except User.DoesNotExist:
        print("✗ Usuário professor não encontrado")
    
    try:
        aluno = User.objects.get(username='aluno')
        print(f"✓ Usuário aluno encontrado: {aluno.get_full_name()}")
    except User.DoesNotExist:
        print("✗ Usuário aluno não encontrado")
    
    print()

def test_urls():
    """Testa se as URLs estão configuradas"""
    print("=" * 60)
    print("TESTANDO URLs")
    print("=" * 60)
    
    from django.urls import reverse
    
    urls_to_test = [
        ('accounts:login', 'Login'),
        ('accounts:logout', 'Logout'),
        ('admin_panel:dashboard', 'Dashboard Admin'),
        ('admin_panel:listar_notificacoes', 'Listar Notificações'),
        ('admin_panel:criar_notificacao', 'Criar Notificação'),
        ('student_portal:home', 'Portal do Aluno'),
        ('student_portal:meus_grupos', 'Meus Grupos'),
    ]
    
    for url_name, description in urls_to_test:
        try:
            url = reverse(url_name)
            print(f"✓ {description}: {url}")
        except Exception as e:
            print(f"✗ {description}: ERRO - {e}")
    
    print()

def test_templates():
    """Testa se os templates existem"""
    print("=" * 60)
    print("TESTANDO TEMPLATES")
    print("=" * 60)
    
    from django.template.loader import get_template
    
    templates_to_test = [
        'base.html',
        'accounts/login.html',
        'admin_panel/dashboard.html',
        'admin_panel/listar_notificacoes.html',
        'admin_panel/criar_notificacao.html',
        'admin_panel/editar_notificacao.html',
        'student_portal/home.html',
        'student_portal/meus_grupos.html',
        'student_portal/notificacao_detalhes.html',
    ]
    
    for template_name in templates_to_test:
        try:
            get_template(template_name)
            print(f"✓ {template_name}")
        except Exception as e:
            print(f"✗ {template_name}: ERRO - {e}")
    
    print()

def test_permissions():
    """Testa permissões de usuários"""
    print("=" * 60)
    print("TESTANDO PERMISSÕES")
    print("=" * 60)
    
    try:
        admin = User.objects.get(username='admin')
        print(f"✓ Admin é admin? {admin.is_admin_user()}")
        print(f"✓ Admin é aluno? {admin.is_student_user()}")
    except User.DoesNotExist:
        print("✗ Usuário admin não encontrado")
    
    try:
        aluno = User.objects.get(username='aluno')
        print(f"✓ Aluno é admin? {aluno.is_admin_user()}")
        print(f"✓ Aluno é aluno? {aluno.is_student_user()}")
    except User.DoesNotExist:
        print("✗ Usuário aluno não encontrado")
    
    print()

def test_sample_data():
    """Testa dados de exemplo"""
    print("=" * 60)
    print("TESTANDO DADOS DE EXEMPLO")
    print("=" * 60)
    
    # Verificar grupos
    grupos = Grupo.objects.filter(ativo=True)
    print(f"✓ Grupos ativos: {grupos.count()}")
    for grupo in grupos[:3]:
        print(f"  - {grupo.nome} ({grupo.icone})")
    
    # Verificar notificações
    notificacoes = Notificacao.objects.filter(publicada=True)
    print(f"✓ Notificações publicadas: {notificacoes.count()}")
    for notif in notificacoes[:3]:
        print(f"  - {notif.titulo} (Prioridade: {notif.get_prioridade_display()})")
    
    # Verificar inscrições
    try:
        aluno = User.objects.get(username='aluno')
        inscricoes = Inscricao.objects.filter(usuario=aluno, ativo=True)
        print(f"✓ Aluno inscrito em {inscricoes.count()} grupos:")
        for inscricao in inscricoes:
            print(f"  - {inscricao.grupo.nome}")
    except User.DoesNotExist:
        print("✗ Usuário aluno não encontrado")
    
    print()

def main():
    """Executa todos os testes"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "TESTE DO SISTEMA IFBA NOTIFICAÇÕES" + " " * 14 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    test_models()
    test_urls()
    test_templates()
    test_permissions()
    test_sample_data()
    
    print("=" * 60)
    print("RESUMO")
    print("=" * 60)
    print("✓ Todos os testes foram executados!")
    print()
    print("PRÓXIMOS PASSOS:")
    print("1. Execute o servidor: uv run python manage.py runserver")
    print("2. Acesse: http://127.0.0.1:8000/")
    print("3. Faça login com:")
    print("   - Admin: admin / admin123")
    print("   - Professor: professor / prof123")
    print("   - Aluno: aluno / aluno123")
    print("=" * 60)
    print()

if __name__ == '__main__':
    main()

