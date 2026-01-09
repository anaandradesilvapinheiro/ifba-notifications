from django.db import models
from django.utils import timezone
from notifications.models import Notificacao
from accounts.models import User


class NotificationChannelConfig(models.Model):
    """
    Configuração de canais de notificação.
    Permite habilitar/desabilitar canais e configurar parâmetros.
    """
    CHANNEL_CHOICES = [
        ('EMAIL', 'Email'),
        ('SMS', 'SMS'),
        ('WHATSAPP', 'WhatsApp'),
        ('PUSH', 'Push Notification'),
    ]

    canal = models.CharField(max_length=20, choices=CHANNEL_CHOICES, unique=True)
    ativo = models.BooleanField(default=True, help_text='Canal está ativo?')
    configuracao = models.JSONField(
        default=dict,
        blank=True,
        help_text='Configurações específicas do canal (JSON)'
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuração de Canal'
        verbose_name_plural = 'Configurações de Canais'
        ordering = ['canal']

    def __str__(self):
        status = "Ativo" if self.ativo else "Inativo"
        return f"{self.get_canal_display()} - {status}"


class NotificationDelivery(models.Model):
    """
    Rastreamento de envios de notificações por diferentes canais.
    Registra tentativas, sucessos e falhas.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pendente'),
        ('SENDING', 'Enviando'),
        ('SENT', 'Enviado'),
        ('FAILED', 'Falhou'),
        ('DELIVERED', 'Entregue'),
        ('READ', 'Lido'),
    ]

    notificacao = models.ForeignKey(
        Notificacao,
        on_delete=models.CASCADE,
        related_name='deliveries'
    )
    destinatario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notification_deliveries'
    )
    canal = models.CharField(max_length=20, choices=NotificationChannelConfig.CHANNEL_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    # Informações de envio
    enviado_em = models.DateTimeField(null=True, blank=True)
    entregue_em = models.DateTimeField(null=True, blank=True)
    lido_em = models.DateTimeField(null=True, blank=True)

    # Detalhes técnicos
    destinatario_endereco = models.CharField(
        max_length=255,
        help_text='Email, telefone, etc'
    )
    mensagem_id = models.CharField(
        max_length=255,
        blank=True,
        help_text='ID externo da mensagem (ex: Message-ID do email)'
    )
    erro_mensagem = models.TextField(
        blank=True,
        help_text='Mensagem de erro se falhou'
    )
    tentativas = models.IntegerField(default=0)

    # Metadados
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text='Dados adicionais sobre o envio'
    )

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Entrega de Notificação'
        verbose_name_plural = 'Entregas de Notificações'
        ordering = ['-criado_em']
        indexes = [
            models.Index(fields=['notificacao', 'destinatario', 'canal']),
            models.Index(fields=['status']),
            models.Index(fields=['criado_em']),
        ]

    def __str__(self):
        return f"{self.notificacao.titulo} → {self.destinatario.get_full_name()} via {self.get_canal_display()}"

    def marcar_como_enviado(self, mensagem_id=''):
        """Marca a entrega como enviada"""
        self.status = 'SENT'
        self.enviado_em = timezone.now()
        self.mensagem_id = mensagem_id
        self.save()

    def marcar_como_falhou(self, erro):
        """Marca a entrega como falha"""
        self.status = 'FAILED'
        self.erro_mensagem = str(erro)
        self.tentativas += 1
        self.save()

    def marcar_como_entregue(self):
        """Marca a entrega como entregue"""
        self.status = 'DELIVERED'
        self.entregue_em = timezone.now()
        self.save()

    def marcar_como_lido(self):
        """Marca a entrega como lida"""
        self.status = 'READ'
        self.lido_em = timezone.now()
        self.save()


class UserChannelPreference(models.Model):
    """
    Preferências de canal de cada usuário.
    Permite que usuários escolham como querem receber notificações.
    """
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='channel_preferences'
    )
    canal = models.CharField(max_length=20, choices=NotificationChannelConfig.CHANNEL_CHOICES)
    ativo = models.BooleanField(
        default=True,
        help_text='Usuário quer receber notificações por este canal?'
    )

    # Configurações específicas do usuário
    endereco = models.CharField(
        max_length=255,
        blank=True,
        help_text='Email alternativo, telefone, etc'
    )

    # Filtros de prioridade
    prioridade_minima = models.CharField(
        max_length=20,
        choices=Notificacao.Prioridade.choices,
        default=Notificacao.Prioridade.BAIXA,
        help_text='Receber apenas notificações com esta prioridade ou superior'
    )

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Preferência de Canal'
        verbose_name_plural = 'Preferências de Canais'
        unique_together = ['usuario', 'canal']
        ordering = ['usuario', 'canal']

    def __str__(self):
        status = "Ativo" if self.ativo else "Inativo"
        return f"{self.usuario.get_full_name()} - {self.get_canal_display()} ({status})"

    def get_endereco_efetivo(self):
        """Retorna o endereço a ser usado (alternativo ou padrão do usuário)"""
        if self.endereco:
            return self.endereco

        # Retornar endereço padrão baseado no canal
        if self.canal == 'EMAIL':
            return self.usuario.email
        elif self.canal == 'SMS' or self.canal == 'WHATSAPP':
            return self.usuario.telefone

        return ''
