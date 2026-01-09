#!/usr/bin/env python
"""
Script de teste para importação de alunos via CSV.
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ifba_notifications.settings')
django.setup()

from accounts.models import User
from django.db.models import Q
from django.db import transaction
import csv


def test_csv_import():
    """Testa a importação de alunos do arquivo CSV"""
    print("=" * 60)
    print("TESTE DE IMPORTAÇÃO DE ALUNOS VIA CSV")
    print("=" * 60)
    print()
    
    # Ler arquivo CSV
    csv_file_path = 'test_import_alunos.csv'
    
    if not os.path.exists(csv_file_path):
        print(f"❌ Arquivo {csv_file_path} não encontrado")
        return
    
    print(f"📄 Lendo arquivo: {csv_file_path}")
    print()
    
    with open(csv_file_path, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        # Validar cabeçalhos
        required_fields = ['nome', 'email', 'matricula']
        if not all(field in csv_reader.fieldnames for field in required_fields):
            print(f"❌ O CSV deve conter as colunas: {', '.join(required_fields)}")
            return
        
        print(f"✅ Cabeçalhos validados: {', '.join(csv_reader.fieldnames)}")
        print()
        
        # Processar linhas
        criados = 0
        atualizados = 0
        erros = []
        
        print("📊 Processando alunos...")
        print("-" * 60)
        
        with transaction.atomic():
            for row_num, row in enumerate(csv_reader, start=2):
                try:
                    # Validar dados
                    nome = row.get('nome', '').strip()
                    email = row.get('email', '').strip()
                    matricula = row.get('matricula', '').strip()
                    
                    if not nome or not email or not matricula:
                        erros.append(f'Linha {row_num}: Dados incompletos')
                        print(f"⚠️  Linha {row_num}: Dados incompletos - pulando")
                        continue
                    
                    # Separar nome
                    nome_parts = nome.split(maxsplit=1)
                    first_name = nome_parts[0]
                    last_name = nome_parts[1] if len(nome_parts) > 1 else ''
                    
                    # Verificar se usuário já existe
                    usuario_existente = User.objects.filter(
                        Q(email=email) | Q(matricula=matricula)
                    ).first()
                    
                    if usuario_existente:
                        # Atualizar
                        usuario_existente.first_name = first_name
                        usuario_existente.last_name = last_name
                        usuario_existente.email = email
                        usuario_existente.matricula = matricula
                        usuario_existente.user_type = User.UserType.STUDENT
                        usuario_existente.save()
                        atualizados += 1
                        print(f"🔄 Linha {row_num}: Atualizado - {nome} ({email})")
                    else:
                        # Criar novo
                        # Username = matrícula (mais intuitivo para alunos)
                        username = matricula

                        # Criar usuário
                        usuario = User.objects.create_user(
                            username=username,
                            email=email,
                            password=matricula,  # Senha = matrícula
                            first_name=first_name,
                            last_name=last_name,
                            matricula=matricula,
                            user_type=User.UserType.STUDENT
                        )
                        criados += 1
                        print(f"✅ Linha {row_num}: Criado - {nome} ({email}) - Username: {username}")
                        
                except Exception as e:
                    erros.append(f'Linha {row_num}: {str(e)}')
                    print(f"❌ Linha {row_num}: Erro - {str(e)}")
    
    print("-" * 60)
    print()
    print("📈 RESULTADO DA IMPORTAÇÃO:")
    print(f"   ✅ Criados: {criados}")
    print(f"   🔄 Atualizados: {atualizados}")
    print(f"   ❌ Erros: {len(erros)}")
    print()
    
    if erros:
        print("⚠️  ERROS ENCONTRADOS:")
        for erro in erros:
            print(f"   - {erro}")
        print()
    
    # Verificar alunos criados
    print("=" * 60)
    print("VERIFICAÇÃO DOS ALUNOS CRIADOS")
    print("=" * 60)
    print()
    
    alunos = User.objects.filter(user_type=User.UserType.STUDENT).order_by('-date_joined')[:10]
    
    print(f"📋 Últimos {len(alunos)} alunos cadastrados:")
    print()
    
    for aluno in alunos:
        print(f"👤 {aluno.get_full_name()}")
        print(f"   Username: {aluno.username}")
        print(f"   Email: {aluno.email}")
        print(f"   Matrícula: {aluno.matricula}")
        print(f"   Cadastrado em: {aluno.date_joined.strftime('%d/%m/%Y %H:%M')}")
        print()
    
    # Testar login com um dos alunos
    print("=" * 60)
    print("TESTE DE LOGIN")
    print("=" * 60)
    print()
    
    if criados > 0:
        # Pegar primeiro aluno criado
        aluno_teste = User.objects.filter(
            user_type=User.UserType.STUDENT,
            matricula='20241001'
        ).first()
        
        if aluno_teste:
            print(f"🔐 Testando login do aluno: {aluno_teste.get_full_name()}")
            print(f"   Username: {aluno_teste.username}")
            print(f"   Senha (matrícula): {aluno_teste.matricula}")
            
            # Testar autenticação
            from django.contrib.auth import authenticate
            user = authenticate(username=aluno_teste.username, password=aluno_teste.matricula)
            
            if user:
                print(f"   ✅ Login bem-sucedido!")
            else:
                print(f"   ❌ Falha no login")
            print()
    
    print("=" * 60)
    print("✅ TESTE CONCLUÍDO!")
    print("=" * 60)


if __name__ == '__main__':
    test_csv_import()

