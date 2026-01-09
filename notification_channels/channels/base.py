"""
Classe base abstrata para canais de notificação.
Define a interface que todos os canais devem implementar.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from django.db import transaction
from notifications.models import Notificacao
from accounts.models import User
from notification_channels.models import NotificationDelivery, UserChannelPreference


class NotificationChannel(ABC):
    """
    Classe base abstrata para canais de notificação.
    
    Todos os canais (Email, SMS, WhatsApp, etc) devem herdar desta classe
    e implementar os métodos abstratos.
    """
    
    # Nome do canal (deve ser sobrescrito nas subclasses)
    CHANNEL_NAME = None
    
    def __init__(self):
        if self.CHANNEL_NAME is None:
            raise NotImplementedError("CHANNEL_NAME deve ser definido na subclasse")
    
    @abstractmethod
    def send(self, notificacao: Notificacao, destinatario: User, **kwargs) -> bool:
        """
        Envia uma notificação para um destinatário específico.
        
        Args:
            notificacao: Instância de Notificacao a ser enviada
            destinatario: Instância de User que receberá a notificação
            **kwargs: Argumentos adicionais específicos do canal
        
        Returns:
            bool: True se enviado com sucesso, False caso contrário
        """
        pass
    
    @abstractmethod
    def get_recipient_address(self, destinatario: User) -> str:
        """
        Obtém o endereço do destinatário para este canal.
        
        Args:
            destinatario: Instância de User
        
        Returns:
            str: Endereço (email, telefone, etc)
        """
        pass
    
    def send_bulk(self, notificacao: Notificacao, destinatarios: List[User], **kwargs) -> Dict[str, Any]:
        """
        Envia uma notificação para múltiplos destinatários.
        
        Args:
            notificacao: Instância de Notificacao a ser enviada
            destinatarios: Lista de instâncias de User
            **kwargs: Argumentos adicionais específicos do canal
        
        Returns:
            dict: Estatísticas do envio (total, sucesso, falhas)
        """
        total = len(destinatarios)
        sucesso = 0
        falhas = 0
        erros = []
        
        for destinatario in destinatarios:
            try:
                if self.send(notificacao, destinatario, **kwargs):
                    sucesso += 1
                else:
                    falhas += 1
            except Exception as e:
                falhas += 1
                erros.append({
                    'destinatario': destinatario.get_full_name(),
                    'erro': str(e)
                })
        
        return {
            'total': total,
            'sucesso': sucesso,
            'falhas': falhas,
            'erros': erros
        }
    
    def create_delivery_record(
        self,
        notificacao: Notificacao,
        destinatario: User,
        endereco: str,
        status: str = 'PENDING'
    ) -> NotificationDelivery:
        """
        Cria um registro de entrega para rastreamento.
        
        Args:
            notificacao: Instância de Notificacao
            destinatario: Instância de User
            endereco: Endereço de destino (email, telefone, etc)
            status: Status inicial da entrega
        
        Returns:
            NotificationDelivery: Registro criado
        """
        return NotificationDelivery.objects.create(
            notificacao=notificacao,
            destinatario=destinatario,
            canal=self.CHANNEL_NAME,
            status=status,
            destinatario_endereco=endereco
        )
    
    def should_send_to_user(self, destinatario: User, notificacao: Notificacao) -> bool:
        """
        Verifica se deve enviar a notificação para o usuário baseado nas preferências.
        
        Args:
            destinatario: Instância de User
            notificacao: Instância de Notificacao
        
        Returns:
            bool: True se deve enviar, False caso contrário
        """
        try:
            # Verificar se usuário tem preferência para este canal
            preferencia = UserChannelPreference.objects.get(
                usuario=destinatario,
                canal=self.CHANNEL_NAME
            )
            
            # Verificar se canal está ativo para o usuário
            if not preferencia.ativo:
                return False
            
            # Verificar prioridade mínima
            prioridades = ['BAIXA', 'NORMAL', 'ALTA', 'URGENTE']
            prioridade_notif_idx = prioridades.index(notificacao.prioridade)
            prioridade_min_idx = prioridades.index(preferencia.prioridade_minima)
            
            if prioridade_notif_idx < prioridade_min_idx:
                return False
            
            return True
            
        except UserChannelPreference.DoesNotExist:
            # Se não tem preferência configurada, enviar por padrão
            return True
    
    def get_filtered_recipients(
        self,
        notificacao: Notificacao,
        destinatarios: List[User]
    ) -> List[User]:
        """
        Filtra destinatários baseado nas preferências de canal.
        
        Args:
            notificacao: Instância de Notificacao
            destinatarios: Lista de instâncias de User
        
        Returns:
            List[User]: Lista filtrada de destinatários
        """
        return [
            dest for dest in destinatarios
            if self.should_send_to_user(dest, notificacao)
        ]
    
    @abstractmethod
    def validate_configuration(self) -> bool:
        """
        Valida se o canal está configurado corretamente.
        
        Returns:
            bool: True se configurado corretamente, False caso contrário
        """
        pass
    
    def get_channel_display_name(self) -> str:
        """
        Retorna o nome de exibição do canal.
        
        Returns:
            str: Nome de exibição
        """
        channel_names = {
            'EMAIL': 'Email',
            'SMS': 'SMS',
            'WHATSAPP': 'WhatsApp',
            'PUSH': 'Push Notification'
        }
        return channel_names.get(self.CHANNEL_NAME, self.CHANNEL_NAME)

