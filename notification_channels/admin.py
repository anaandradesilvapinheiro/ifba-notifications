from django.contrib import admin
from .models import NotificationChannelConfig, NotificationDelivery, UserChannelPreference


@admin.register(NotificationChannelConfig)
class NotificationChannelConfigAdmin(admin.ModelAdmin):
    list_display = ['canal', 'ativo', 'criado_em', 'atualizado_em']
    list_filter = ['ativo', 'canal']
    search_fields = ['canal']
    readonly_fields = ['criado_em', 'atualizado_em']

    fieldsets = (
        ('Informações Básicas', {
            'fields': ('canal', 'ativo')
        }),
        ('Configuração', {
            'fields': ('configuracao',),
            'classes': ('collapse',)
        }),
        ('Metadados', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationDelivery)
class NotificationDeliveryAdmin(admin.ModelAdmin):
    list_display = [
        'notificacao',
        'destinatario',
        'canal',
        'status',
        'destinatario_endereco',
        'tentativas',
        'enviado_em',
        'criado_em'
    ]
    list_filter = ['canal', 'status', 'criado_em', 'enviado_em']
    search_fields = [
        'notificacao__titulo',
        'destinatario__username',
        'destinatario__email',
        'destinatario_endereco',
        'mensagem_id'
    ]
    readonly_fields = [
        'criado_em',
        'atualizado_em',
        'enviado_em',
        'entregue_em',
        'lido_em'
    ]
    date_hierarchy = 'criado_em'

    fieldsets = (
        ('Informações Básicas', {
            'fields': ('notificacao', 'destinatario', 'canal', 'status')
        }),
        ('Detalhes de Envio', {
            'fields': (
                'destinatario_endereco',
                'mensagem_id',
                'tentativas',
                'erro_mensagem'
            )
        }),
        ('Timestamps', {
            'fields': (
                'criado_em',
                'enviado_em',
                'entregue_em',
                'lido_em',
                'atualizado_em'
            ),
            'classes': ('collapse',)
        }),
        ('Metadados', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        # Não permitir criação manual via admin
        return False


@admin.register(UserChannelPreference)
class UserChannelPreferenceAdmin(admin.ModelAdmin):
    list_display = [
        'usuario',
        'canal',
        'ativo',
        'prioridade_minima',
        'endereco',
        'criado_em'
    ]
    list_filter = ['canal', 'ativo', 'prioridade_minima', 'criado_em']
    search_fields = [
        'usuario__username',
        'usuario__email',
        'usuario__first_name',
        'usuario__last_name',
        'endereco'
    ]
    readonly_fields = ['criado_em', 'atualizado_em']

    fieldsets = (
        ('Usuário e Canal', {
            'fields': ('usuario', 'canal', 'ativo')
        }),
        ('Configurações', {
            'fields': ('endereco', 'prioridade_minima')
        }),
        ('Metadados', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )
