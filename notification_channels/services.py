"""
Serviços para envio de notificações por diferentes canais.
"""
from typing import List, Dict, Any
import logging

from notifications.models import Notificacao, Inscricao
from accounts.models import User
from .channels.email_channel import EmailChannel
from .models import NotificationChannelConfig

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Serviço principal para envio de notificações.
    Gerencia o envio por diferentes canais.
    """
    
    def __init__(self):
        self.channels = {
            'EMAIL': EmailChannel(),
        }
    
    def send_notification(
        self,
        notificacao: Notificacao,
        canais: List[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Envia uma notificação pelos canais especificados.
        
        Args:
            notificacao: Instância de Notificacao a ser enviada
            canais: Lista de canais a usar (ex: ['EMAIL', 'SMS'])
                   Se None, usa apenas EMAIL
            **kwargs: Argumentos adicionais para os canais
        
        Returns:
            dict: Resultados do envio por canal
        """
        if canais is None:
            canais = ['EMAIL']
        
        # Obter destinatários (usuários inscritos nos grupos da notificação)
        destinatarios = self.get_notification_recipients(notificacao)
        
        if not destinatarios:
            logger.warning(f"Notificação {notificacao.id} não tem destinatários")
            return {
                'total_destinatarios': 0,
                'canais': {}
            }
        
        resultados = {
            'total_destinatarios': len(destinatarios),
            'canais': {}
        }
        
        # Enviar por cada canal
        for canal_nome in canais:
            if canal_nome not in self.channels:
                logger.warning(f"Canal {canal_nome} não está disponível")
                continue
            
            # Verificar se canal está ativo
            if not self.is_channel_active(canal_nome):
                logger.info(f"Canal {canal_nome} está desativado")
                resultados['canais'][canal_nome] = {
                    'ativo': False,
                    'enviado': False
                }
                continue
            
            # Obter canal
            channel = self.channels[canal_nome]
            
            # Validar configuração
            if not channel.validate_configuration():
                logger.error(f"Canal {canal_nome} não está configurado corretamente")
                resultados['canais'][canal_nome] = {
                    'erro': 'Configuração inválida',
                    'enviado': False
                }
                continue
            
            # Enviar
            try:
                if hasattr(channel, 'send_bulk_optimized'):
                    # Usar envio em lote otimizado se disponível
                    resultado = channel.send_bulk_optimized(notificacao, destinatarios, **kwargs)
                else:
                    # Usar envio em lote padrão
                    resultado = channel.send_bulk(notificacao, destinatarios, **kwargs)
                
                resultados['canais'][canal_nome] = resultado
                
            except Exception as e:
                logger.error(f"Erro ao enviar por {canal_nome}: {e}")
                resultados['canais'][canal_nome] = {
                    'erro': str(e),
                    'enviado': False
                }
        
        return resultados
    
    def get_notification_recipients(self, notificacao: Notificacao) -> List[User]:
        """
        Obtém a lista de destinatários de uma notificação.
        
        Retorna todos os usuários inscritos nos grupos da notificação.
        
        Args:
            notificacao: Instância de Notificacao
        
        Returns:
            List[User]: Lista de usuários destinatários
        """
        # Obter IDs dos grupos da notificação
        grupos_ids = notificacao.grupos.values_list('id', flat=True)
        
        # Obter usuários inscritos nesses grupos
        inscricoes = Inscricao.objects.filter(
            grupo_id__in=grupos_ids,
            ativo=True
        ).select_related('usuario').distinct()
        
        # Extrair usuários únicos
        usuarios = list(set([inscricao.usuario for inscricao in inscricoes]))
        
        return usuarios
    
    def is_channel_active(self, canal_nome: str) -> bool:
        """
        Verifica se um canal está ativo.
        
        Args:
            canal_nome: Nome do canal (ex: 'EMAIL')
        
        Returns:
            bool: True se ativo, False caso contrário
        """
        try:
            config = NotificationChannelConfig.objects.get(canal=canal_nome)
            return config.ativo
        except NotificationChannelConfig.DoesNotExist:
            # Se não tem configuração, considerar ativo por padrão
            return True
    
    def send_test_notification(self, canal_nome: str, destinatario: User) -> bool:
        """
        Envia uma notificação de teste.
        
        Args:
            canal_nome: Nome do canal (ex: 'EMAIL')
            destinatario: Usuário que receberá o teste
        
        Returns:
            bool: True se enviado com sucesso
        """
        if canal_nome not in self.channels:
            logger.error(f"Canal {canal_nome} não está disponível")
            return False
        
        channel = self.channels[canal_nome]
        
        # Criar notificação de teste (não salva no banco)
        from notifications.models import Notificacao
        notificacao_teste = Notificacao(
            titulo="Teste de Notificação",
            conteudo="Esta é uma notificação de teste do sistema IFBA Notificações.\n\nSe você recebeu esta mensagem, o canal está funcionando corretamente!",
            autor=destinatario,
            prioridade='NORMAL',
            publicada=True
        )
        
        try:
            return channel.send(notificacao_teste, destinatario)
        except Exception as e:
            logger.error(f"Erro ao enviar notificação de teste: {e}")
            return False


# Instância global do serviço
notification_service = NotificationService()

