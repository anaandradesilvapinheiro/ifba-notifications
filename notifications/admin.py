from django.contrib import admin
from .models import Grupo, Notificacao, Anexo, Inscricao, LeituraNotificacao


class AnexoInline(admin.TabularInline):
    """Inline para anexos de notificações"""
    model = Anexo
    extra = 1
    fields = ['arquivo', 'nome_original', 'tamanho', 'tipo_arquivo']
    readonly_fields = ['tamanho']


@admin.register(Grupo)
class GrupoAdmin(admin.ModelAdmin):
    """Configuração do admin para Grupo"""

    list_display = ['nome', 'descricao_curta', 'cor', 'icone', 'ativo', 'total_inscritos', 'criado_em']
    list_filter = ['ativo', 'criado_em']
    search_fields = ['nome', 'descricao']
    list_editable = ['ativo']

    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome', 'descricao', 'ativo')
        }),
        ('Aparência', {
            'fields': ('cor', 'icone')
        }),
    )

    def descricao_curta(self, obj):
        """Retorna descrição truncada"""
        if len(obj.descricao) > 50:
            return f"{obj.descricao[:50]}..."
        return obj.descricao
    descricao_curta.short_description = 'Descrição'


@admin.register(Notificacao)
class NotificacaoAdmin(admin.ModelAdmin):
    """Configuração do admin para Notificação"""

    list_display = ['titulo', 'autor', 'prioridade', 'publicada', 'data_publicacao', 'total_grupos']
    list_filter = ['prioridade', 'publicada', 'data_publicacao', 'grupos']
    search_fields = ['titulo', 'conteudo', 'autor__username', 'autor__first_name', 'autor__last_name']
    filter_horizontal = ['grupos']
    date_hierarchy = 'data_publicacao'
    inlines = [AnexoInline]

    fieldsets = (
        ('Informações Básicas', {
            'fields': ('titulo', 'conteudo', 'autor')
        }),
        ('Destinatários', {
            'fields': ('grupos',)
        }),
        ('Configurações', {
            'fields': ('prioridade', 'publicada', 'data_publicacao')
        }),
    )

    def total_grupos(self, obj):
        """Retorna o total de grupos destinatários"""
        return obj.grupos.count()
    total_grupos.short_description = 'Grupos'

    def save_model(self, request, obj, form, change):
        """Define o autor automaticamente se for uma nova notificação"""
        if not change:
            obj.autor = request.user
        super().save_model(request, obj, form, change)


@admin.register(Anexo)
class AnexoAdmin(admin.ModelAdmin):
    """Configuração do admin para Anexo"""

    list_display = ['nome_original', 'notificacao', 'get_tamanho_formatado', 'tipo_arquivo', 'enviado_em']
    list_filter = ['tipo_arquivo', 'enviado_em']
    search_fields = ['nome_original', 'notificacao__titulo']
    readonly_fields = ['tamanho', 'enviado_em']


@admin.register(Inscricao)
class InscricaoAdmin(admin.ModelAdmin):
    """Configuração do admin para Inscrição"""

    list_display = ['usuario', 'grupo', 'ativo', 'inscrito_em']
    list_filter = ['ativo', 'grupo', 'inscrito_em']
    search_fields = ['usuario__username', 'usuario__first_name', 'usuario__last_name', 'grupo__nome']
    list_editable = ['ativo']
    date_hierarchy = 'inscrito_em'


@admin.register(LeituraNotificacao)
class LeituraNotificacaoAdmin(admin.ModelAdmin):
    """Configuração do admin para LeituraNotificacao"""

    list_display = ['usuario', 'notificacao', 'lida_em']
    list_filter = ['lida_em']
    search_fields = ['usuario__username', 'notificacao__titulo']
    date_hierarchy = 'lida_em'
    readonly_fields = ['lida_em']
