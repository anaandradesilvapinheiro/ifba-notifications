#!/usr/bin/env python
"""
Script de teste para o canal de email.
Testa o envio de notificações por email.
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ifba_notifications.settings')
django.setup()

from accounts.models import User
from notifications.models import Notificacao, Grupo
from notification_channels.channels.email_channel import EmailChannel
from notification_channels.services import notification_service


def test_email_configuration():
    """Testa se o canal de email está configurado corretamente"""
    print("=" * 60)
    print("TESTE 1: Validação de Configuração")
    print("=" * 60)
    
    channel = EmailChannel()
    is_valid = channel.validate_configuration()
    
    if is_valid:
        print("✅ Canal de email configurado corretamente!")
    else:
        print("❌ Canal de email NÃO está configurado corretamente")
    
    print()


def test_send_single_email():
    """Testa envio de email para um único destinatário"""
    print("=" * 60)
    print("TESTE 2: Envio de Email Individual")
    print("=" * 60)
    
    # Obter usuário de teste
    try:
        usuario = User.objects.get(username='aluno')
        print(f"📧 Destinatário: {usuario.get_full_name()} ({usuario.email})")
    except User.DoesNotExist:
        print("❌ Usuário 'aluno' não encontrado. Execute create_test_users.py primeiro.")
        return
    
    # Obter ou criar grupo de teste
    grupo, created = Grupo.objects.get_or_create(
        nome='Teste Email',
        defaults={
            'descricao': 'Grupo para testes de email',
            'cor': '#0d6efd',
            'icone': '📧'
        }
    )
    
    # Criar notificação de teste
    try:
        autor = User.objects.get(username='professor')
    except User.DoesNotExist:
        print("❌ Usuário 'professor' não encontrado. Execute create_test_users.py primeiro.")
        return
    
    notificacao = Notificacao.objects.create(
        titulo='Teste de Envio de Email',
        conteudo='Esta é uma notificação de teste para verificar o envio de emails.\n\nSe você recebeu este email, o sistema está funcionando corretamente! 🎉',
        autor=autor,
        prioridade='NORMAL',
        publicada=True
    )
    notificacao.grupos.add(grupo)
    
    print(f"📝 Notificação criada: {notificacao.titulo}")
    print(f"📋 Grupo: {grupo.nome}")
    print()
    
    # Enviar email
    channel = EmailChannel()
    success = channel.send(notificacao, usuario)
    
    if success:
        print("✅ Email enviado com sucesso!")
        print("\n📬 Verifique o console para ver o email enviado.")
    else:
        print("❌ Falha ao enviar email")
    
    print()


def test_send_bulk_email():
    """Testa envio de email em lote"""
    print("=" * 60)
    print("TESTE 3: Envio de Email em Lote")
    print("=" * 60)
    
    # Obter notificação mais recente
    try:
        notificacao = Notificacao.objects.filter(publicada=True).latest('data_publicacao')
        print(f"📝 Notificação: {notificacao.titulo}")
    except Notificacao.DoesNotExist:
        print("❌ Nenhuma notificação publicada encontrada")
        return
    
    # Obter destinatários
    destinatarios = notification_service.get_notification_recipients(notificacao)
    
    if not destinatarios:
        print("⚠️  Nenhum destinatário encontrado para esta notificação")
        print("   Certifique-se de que há alunos inscritos nos grupos da notificação")
        return
    
    print(f"👥 Destinatários: {len(destinatarios)}")
    for dest in destinatarios:
        print(f"   - {dest.get_full_name()} ({dest.email})")
    print()
    
    # Enviar emails
    resultado = notification_service.send_notification(
        notificacao=notificacao,
        canais=['EMAIL']
    )
    
    print("📊 Resultado do envio:")
    print(f"   Total de destinatários: {resultado['total_destinatarios']}")
    
    if 'EMAIL' in resultado['canais']:
        email_result = resultado['canais']['EMAIL']
        print(f"   ✅ Sucesso: {email_result.get('sucesso', 0)}")
        print(f"   ❌ Falhas: {email_result.get('falhas', 0)}")
        
        if email_result.get('erros'):
            print("\n   Erros:")
            for erro in email_result['erros']:
                print(f"   - {erro}")
    
    print("\n📬 Verifique o console para ver os emails enviados.")
    print()


def test_user_preferences():
    """Testa filtros baseados em preferências do usuário"""
    print("=" * 60)
    print("TESTE 4: Preferências de Usuário")
    print("=" * 60)
    
    from notification_channels.models import UserChannelPreference
    
    # Obter usuário
    try:
        usuario = User.objects.get(username='aluno')
    except User.DoesNotExist:
        print("❌ Usuário 'aluno' não encontrado")
        return
    
    # Criar preferência
    preferencia, created = UserChannelPreference.objects.get_or_create(
        usuario=usuario,
        canal='EMAIL',
        defaults={
            'ativo': True,
            'prioridade_minima': 'NORMAL'
        }
    )
    
    if created:
        print(f"✅ Preferência criada para {usuario.get_full_name()}")
    else:
        print(f"ℹ️  Preferência já existe para {usuario.get_full_name()}")
    
    print(f"   Canal: {preferencia.get_canal_display()}")
    print(f"   Ativo: {'Sim' if preferencia.ativo else 'Não'}")
    print(f"   Prioridade mínima: {preferencia.get_prioridade_minima_display()}")
    print(f"   Email: {preferencia.get_endereco_efetivo()}")
    print()


def test_delivery_tracking():
    """Testa rastreamento de entregas"""
    print("=" * 60)
    print("TESTE 5: Rastreamento de Entregas")
    print("=" * 60)
    
    from notification_channels.models import NotificationDelivery
    
    # Obter últimas entregas
    deliveries = NotificationDelivery.objects.select_related(
        'notificacao', 'destinatario'
    ).order_by('-criado_em')[:5]
    
    if not deliveries:
        print("ℹ️  Nenhuma entrega registrada ainda")
        return
    
    print(f"📦 Últimas {len(deliveries)} entregas:")
    print()
    
    for delivery in deliveries:
        status_icon = {
            'PENDING': '⏳',
            'SENDING': '📤',
            'SENT': '✅',
            'FAILED': '❌',
            'DELIVERED': '📬',
            'READ': '👁️'
        }.get(delivery.status, '❓')
        
        print(f"{status_icon} {delivery.get_status_display()}")
        print(f"   Notificação: {delivery.notificacao.titulo}")
        print(f"   Destinatário: {delivery.destinatario.get_full_name()}")
        print(f"   Email: {delivery.destinatario_endereco}")
        print(f"   Canal: {delivery.get_canal_display()}")
        print(f"   Criado em: {delivery.criado_em.strftime('%d/%m/%Y %H:%M')}")
        
        if delivery.enviado_em:
            print(f"   Enviado em: {delivery.enviado_em.strftime('%d/%m/%Y %H:%M')}")
        
        if delivery.erro_mensagem:
            print(f"   Erro: {delivery.erro_mensagem}")
        
        print()


def main():
    """Executa todos os testes"""
    print("\n")
    print("🧪 TESTES DO CANAL DE EMAIL - IFBA Notificações")
    print("=" * 60)
    print()
    
    try:
        # Teste 1: Validação de configuração
        test_email_configuration()
        
        # Teste 2: Envio individual
        test_send_single_email()
        
        # Teste 3: Envio em lote
        test_send_bulk_email()
        
        # Teste 4: Preferências
        test_user_preferences()
        
        # Teste 5: Rastreamento
        test_delivery_tracking()
        
        print("=" * 60)
        print("✅ TODOS OS TESTES CONCLUÍDOS!")
        print("=" * 60)
        print()
        print("📝 Notas:")
        print("   - Os emails são exibidos no console (EMAIL_BACKEND = console)")
        print("   - Para enviar emails reais, configure SMTP em settings.py")
        print("   - Verifique o admin em /admin/notification_channels/ para ver os registros")
        print()
        
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

