#!/usr/bin/env python
"""
Script para criar dados de exemplo no sistema IFBA Notificações.
Execute com: uv run python create_sample_data.py
"""

import os
import django
from datetime import timedelta

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ifba_notifications.settings')
django.setup()

from django.utils import timezone
from accounts.models import User
from notifications.models import Grupo, Notificacao, Inscricao


def create_sample_data():
    """Cria dados de exemplo para o sistema."""
    
    print("🔧 Criando dados de exemplo...\n")
    
    # Buscar usuários existentes
    try:
        admin = User.objects.get(username='admin')
        professor = User.objects.get(username='professor')
        aluno = User.objects.get(username='aluno')
    except User.DoesNotExist:
        print("❌ Erro: Execute primeiro o script create_test_users.py")
        return
    
    # Criar grupos
    print("📁 Criando grupos...")
    
    grupos_data = [
        {
            'nome': 'Avisos Gerais',
            'descricao': 'Avisos gerais para toda a comunidade acadêmica',
            'cor': '#28a745',
            'icone': 'fa-bullhorn'
        },
        {
            'nome': 'Informática - 3º Ano',
            'descricao': 'Turma de Informática do 3º ano',
            'cor': '#007bff',
            'icone': 'fa-laptop-code'
        },
        {
            'nome': 'Eventos',
            'descricao': 'Eventos, palestras e atividades extracurriculares',
            'cor': '#ffc107',
            'icone': 'fa-calendar-alt'
        },
        {
            'nome': 'Biblioteca',
            'descricao': 'Avisos da biblioteca',
            'cor': '#6f42c1',
            'icone': 'fa-book'
        },
        {
            'nome': 'Secretaria',
            'descricao': 'Comunicados da secretaria acadêmica',
            'cor': '#dc3545',
            'icone': 'fa-file-alt'
        },
        {
            'nome': 'Coordenação',
            'descricao': 'Avisos da coordenação de curso',
            'cor': '#17a2b8',
            'icone': 'fa-user-tie'
        },
    ]
    
    grupos = {}
    for grupo_data in grupos_data:
        grupo, created = Grupo.objects.get_or_create(
            nome=grupo_data['nome'],
            defaults=grupo_data
        )
        grupos[grupo.nome] = grupo
        if created:
            print(f"  ✅ Grupo criado: {grupo.nome}")
        else:
            print(f"  ⚠️  Grupo já existe: {grupo.nome}")
    
    # Inscrever aluno em alguns grupos
    print("\n👥 Criando inscrições...")
    
    inscricoes_aluno = [
        'Avisos Gerais',
        'Informática - 3º Ano',
        'Eventos',
        'Biblioteca',
    ]
    
    for nome_grupo in inscricoes_aluno:
        inscricao, created = Inscricao.objects.get_or_create(
            usuario=aluno,
            grupo=grupos[nome_grupo]
        )
        if created:
            print(f"  ✅ {aluno.username} inscrito em: {nome_grupo}")
        else:
            print(f"  ⚠️  {aluno.username} já inscrito em: {nome_grupo}")
    
    # Criar notificações
    print("\n📢 Criando notificações...")
    
    notificacoes_data = [
        {
            'titulo': 'Bem-vindo ao Sistema de Notificações do IFBA!',
            'conteudo': '''Olá! Este é o novo sistema de notificações do IFBA.

Aqui você receberá avisos importantes sobre:
- Eventos e palestras
- Mudanças de horário
- Comunicados da coordenação
- Avisos da biblioteca e secretaria

Mantenha-se sempre atualizado!''',
            'autor': admin,
            'grupos': ['Avisos Gerais'],
            'prioridade': Notificacao.Prioridade.ALTA,
            'dias_atras': 5
        },
        {
            'titulo': 'Aula de Programação Web - Mudança de Sala',
            'conteudo': '''Atenção turma de Informática!

A aula de Programação Web desta quinta-feira (14/11) será realizada no Laboratório 3 ao invés do Laboratório 1.

Horário: 14h às 16h
Local: Laboratório 3 - Bloco B

Não se atrasem!''',
            'autor': professor,
            'grupos': ['Informática - 3º Ano'],
            'prioridade': Notificacao.Prioridade.URGENTE,
            'dias_atras': 1
        },
        {
            'titulo': 'Palestra: Inteligência Artificial e o Futuro do Trabalho',
            'conteudo': '''Não perca!

📅 Data: 20/11/2024
🕐 Horário: 19h
📍 Local: Auditório Principal

Palestrante: Dr. Carlos Silva (UFBA)

Inscrições abertas até 18/11 pelo link: https://ifba.edu.br/eventos

Haverá certificado de participação!''',
            'autor': professor,
            'grupos': ['Eventos', 'Avisos Gerais'],
            'prioridade': Notificacao.Prioridade.NORMAL,
            'dias_atras': 3
        },
        {
            'titulo': 'Prazo para Renovação de Livros',
            'conteudo': '''Atenção estudantes!

O prazo para renovação de livros emprestados termina em 15/11/2024.

Renove pelo sistema online ou presencialmente na biblioteca.

Evite multas! 📚''',
            'autor': admin,
            'grupos': ['Biblioteca'],
            'prioridade': Notificacao.Prioridade.ALTA,
            'dias_atras': 2
        },
        {
            'titulo': 'Matrícula 2025.1 - Calendário',
            'conteudo': '''Calendário de matrículas para o semestre 2025.1:

📅 Veteranos: 25/11 a 29/11
📅 Calouros: 02/12 a 06/12

Documentos necessários:
- Histórico escolar atualizado
- Comprovante de residência
- Documento de identidade

Mais informações na secretaria.''',
            'autor': admin,
            'grupos': ['Secretaria', 'Avisos Gerais'],
            'prioridade': Notificacao.Prioridade.ALTA,
            'dias_atras': 4
        },
        {
            'titulo': 'Reunião de Coordenação - Informática',
            'conteudo': '''Prezados alunos,

Haverá reunião de coordenação na próxima segunda-feira (18/11) às 10h na sala da coordenação.

Pauta:
- Planejamento do semestre
- Eventos do curso
- Sugestões dos alunos

Representantes de turma são obrigatórios!''',
            'autor': professor,
            'grupos': ['Coordenação', 'Informática - 3º Ano'],
            'prioridade': Notificacao.Prioridade.NORMAL,
            'dias_atras': 0
        },
    ]
    
    for notif_data in notificacoes_data:
        grupos_notif = notif_data.pop('grupos')
        dias_atras = notif_data.pop('dias_atras')
        
        # Ajustar data de publicação
        data_pub = timezone.now() - timedelta(days=dias_atras)
        notif_data['data_publicacao'] = data_pub
        
        # Criar notificação
        notificacao, created = Notificacao.objects.get_or_create(
            titulo=notif_data['titulo'],
            defaults=notif_data
        )
        
        if created:
            # Adicionar grupos
            for nome_grupo in grupos_notif:
                notificacao.grupos.add(grupos[nome_grupo])
            
            print(f"  ✅ Notificação criada: {notificacao.titulo}")
        else:
            print(f"  ⚠️  Notificação já existe: {notificacao.titulo}")
    
    # Estatísticas
    print("\n" + "="*70)
    print("📊 ESTATÍSTICAS DO SISTEMA")
    print("="*70)
    print(f"\n👥 Usuários: {User.objects.count()}")
    print(f"   - Administradores/Professores: {User.objects.filter(user_type=User.UserType.ADMIN).count()}")
    print(f"   - Alunos: {User.objects.filter(user_type=User.UserType.STUDENT).count()}")
    
    print(f"\n📁 Grupos: {Grupo.objects.count()}")
    for grupo in Grupo.objects.all():
        print(f"   - {grupo.nome}: {grupo.total_inscritos()} inscritos, {grupo.total_notificacoes()} notificações")
    
    print(f"\n📢 Notificações: {Notificacao.objects.count()}")
    print(f"   - Publicadas: {Notificacao.objects.filter(publicada=True).count()}")
    print(f"   - Rascunhos: {Notificacao.objects.filter(publicada=False).count()}")
    
    print(f"\n🔔 Inscrições: {Inscricao.objects.count()}")
    print(f"   - Ativas: {Inscricao.objects.filter(ativo=True).count()}")
    
    print("\n" + "="*70)
    print("✨ Dados de exemplo criados com sucesso!")
    print("🚀 Execute: uv run python manage.py runserver")
    print("🌐 Acesse: http://localhost:8000")
    print("="*70 + "\n")


if __name__ == '__main__':
    create_sample_data()

