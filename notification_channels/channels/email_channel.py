"""
Canal de notificação por Email.
Envia notificações via SMTP com templates HTML responsivos.
"""
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
from typing import List
import logging

from .base import NotificationChannel
from notifications.models import Notificacao
from accounts.models import User
from notification_channels.models import UserChannelPreference

logger = logging.getLogger(__name__)


class EmailChannel(NotificationChannel):
    """
    Canal de notificação por Email.
    
    Envia emails HTML responsivos com as notificações.
    Suporta anexos e templates customizados.
    """
    
    CHANNEL_NAME = 'EMAIL'
    
    def send(self, notificacao: Notificacao, destinatario: User, **kwargs) -> bool:
        """
        Envia uma notificação por email para um destinatário.
        
        Args:
            notificacao: Instância de Notificacao a ser enviada
            destinatario: Instância de User que receberá o email
            **kwargs: Argumentos adicionais (template_name, etc)
        
        Returns:
            bool: True se enviado com sucesso, False caso contrário
        """
        try:
            # Obter endereço de email
            email_address = self.get_recipient_address(destinatario)
            
            if not email_address:
                logger.warning(f"Usuário {destinatario.username} não tem email configurado")
                return False
            
            # Criar registro de entrega
            delivery = self.create_delivery_record(
                notificacao=notificacao,
                destinatario=destinatario,
                endereco=email_address,
                status='SENDING'
            )
            
            try:
                # Preparar contexto para o template
                context = {
                    'notificacao': notificacao,
                    'destinatario': destinatario,
                    'grupos': notificacao.grupos.all(),
                    'anexos': notificacao.anexos.all(),
                    'prioridade_badge_class': notificacao.get_prioridade_badge_class(),
                }
                
                # Renderizar template HTML
                template_name = kwargs.get('template_name', 'notification_channels/emails/notificacao.html')
                html_content = render_to_string(template_name, context)
                
                # Criar versão texto plano
                text_content = strip_tags(html_content)
                
                # Preparar assunto
                prioridade_prefix = ''
                if notificacao.prioridade == 'URGENTE':
                    prioridade_prefix = '[URGENTE] '
                elif notificacao.prioridade == 'ALTA':
                    prioridade_prefix = '[IMPORTANTE] '
                
                subject = f"{settings.EMAIL_SUBJECT_PREFIX}{prioridade_prefix}{notificacao.titulo}"
                
                # Criar email
                email = EmailMultiAlternatives(
                    subject=subject,
                    body=text_content,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[email_address],
                )
                
                # Anexar versão HTML
                email.attach_alternative(html_content, "text/html")
                
                # Anexar arquivos se houver
                for anexo in notificacao.anexos.all():
                    try:
                        email.attach_file(anexo.arquivo.path)
                    except Exception as e:
                        logger.warning(f"Erro ao anexar arquivo {anexo.nome_original}: {e}")
                
                # Enviar email
                email.send(fail_silently=False)
                
                # Marcar como enviado
                delivery.marcar_como_enviado(mensagem_id=email.extra_headers.get('Message-ID', ''))
                
                logger.info(f"Email enviado com sucesso para {email_address}")
                return True
                
            except Exception as e:
                # Marcar como falha
                delivery.marcar_como_falhou(e)
                logger.error(f"Erro ao enviar email para {email_address}: {e}")
                return False
                
        except Exception as e:
            logger.error(f"Erro ao processar envio de email: {e}")
            return False
    
    def get_recipient_address(self, destinatario: User) -> str:
        """
        Obtém o endereço de email do destinatário.
        
        Verifica primeiro se há um email alternativo configurado nas preferências,
        caso contrário usa o email padrão do usuário.
        
        Args:
            destinatario: Instância de User
        
        Returns:
            str: Endereço de email
        """
        try:
            # Tentar obter email alternativo das preferências
            preferencia = UserChannelPreference.objects.get(
                usuario=destinatario,
                canal=self.CHANNEL_NAME
            )
            
            if preferencia.endereco:
                return preferencia.endereco
        except UserChannelPreference.DoesNotExist:
            pass
        
        # Retornar email padrão
        return destinatario.email or ''
    
    def validate_configuration(self) -> bool:
        """
        Valida se o canal de email está configurado corretamente.
        
        Verifica se as configurações de email do Django estão definidas.
        
        Returns:
            bool: True se configurado corretamente, False caso contrário
        """
        try:
            # Verificar se EMAIL_BACKEND está configurado
            if not hasattr(settings, 'EMAIL_BACKEND'):
                logger.error("EMAIL_BACKEND não está configurado")
                return False
            
            # Verificar se DEFAULT_FROM_EMAIL está configurado
            if not hasattr(settings, 'DEFAULT_FROM_EMAIL'):
                logger.error("DEFAULT_FROM_EMAIL não está configurado")
                return False
            
            # Se usar SMTP, verificar configurações adicionais
            if 'smtp' in settings.EMAIL_BACKEND.lower():
                required_settings = ['EMAIL_HOST', 'EMAIL_PORT']
                for setting in required_settings:
                    if not hasattr(settings, setting):
                        logger.error(f"{setting} não está configurado")
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Erro ao validar configuração de email: {e}")
            return False
    
    def send_bulk_optimized(self, notificacao: Notificacao, destinatarios: List[User], **kwargs):
        """
        Envia emails em lote de forma otimizada.
        
        Usa connection.send_messages() para enviar múltiplos emails
        em uma única conexão SMTP.
        
        Args:
            notificacao: Instância de Notificacao
            destinatarios: Lista de instâncias de User
            **kwargs: Argumentos adicionais
        
        Returns:
            dict: Estatísticas do envio
        """
        from django.core.mail import get_connection
        
        # Filtrar destinatários baseado nas preferências
        destinatarios_filtrados = self.get_filtered_recipients(notificacao, destinatarios)
        
        if not destinatarios_filtrados:
            return {
                'total': 0,
                'sucesso': 0,
                'falhas': 0,
                'erros': []
            }
        
        messages = []
        delivery_records = []
        
        # Preparar contexto base
        template_name = kwargs.get('template_name', 'notification_channels/emails/notificacao.html')
        
        # Preparar assunto
        prioridade_prefix = ''
        if notificacao.prioridade == 'URGENTE':
            prioridade_prefix = '[URGENTE] '
        elif notificacao.prioridade == 'ALTA':
            prioridade_prefix = '[IMPORTANTE] '
        
        subject = f"{settings.EMAIL_SUBJECT_PREFIX}{prioridade_prefix}{notificacao.titulo}"
        
        # Criar mensagens para cada destinatário
        for destinatario in destinatarios_filtrados:
            email_address = self.get_recipient_address(destinatario)
            
            if not email_address:
                continue
            
            # Criar registro de entrega
            delivery = self.create_delivery_record(
                notificacao=notificacao,
                destinatario=destinatario,
                endereco=email_address,
                status='SENDING'
            )
            delivery_records.append(delivery)
            
            # Preparar contexto
            context = {
                'notificacao': notificacao,
                'destinatario': destinatario,
                'grupos': notificacao.grupos.all(),
                'anexos': notificacao.anexos.all(),
                'prioridade_badge_class': notificacao.get_prioridade_badge_class(),
            }
            
            # Renderizar template
            html_content = render_to_string(template_name, context)
            text_content = strip_tags(html_content)
            
            # Criar email
            email = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email_address],
            )
            email.attach_alternative(html_content, "text/html")
            
            # Anexar arquivos
            for anexo in notificacao.anexos.all():
                try:
                    email.attach_file(anexo.arquivo.path)
                except Exception as e:
                    logger.warning(f"Erro ao anexar arquivo {anexo.nome_original}: {e}")
            
            messages.append(email)
        
        # Enviar todos os emails em uma única conexão
        try:
            connection = get_connection()
            connection.open()
            sent_count = connection.send_messages(messages)
            connection.close()
            
            # Atualizar registros de entrega
            for delivery in delivery_records[:sent_count]:
                delivery.marcar_como_enviado()
            
            # Marcar falhas
            for delivery in delivery_records[sent_count:]:
                delivery.marcar_como_falhou("Falha no envio em lote")
            
            return {
                'total': len(destinatarios_filtrados),
                'sucesso': sent_count,
                'falhas': len(destinatarios_filtrados) - sent_count,
                'erros': []
            }
            
        except Exception as e:
            logger.error(f"Erro ao enviar emails em lote: {e}")
            
            # Marcar todos como falha
            for delivery in delivery_records:
                delivery.marcar_como_falhou(str(e))
            
            return {
                'total': len(destinatarios_filtrados),
                'sucesso': 0,
                'falhas': len(destinatarios_filtrados),
                'erros': [{'erro': str(e)}]
            }

