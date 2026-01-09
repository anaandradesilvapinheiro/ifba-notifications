from django.db import models
from django.conf import settings
from django.utils import timezone


class Grupo(models.Model):
    """
    Modelo para grupos de notificação.
    Exemplos: Turma A, Turma B, Eventos, Avisos Gerais, etc.
    """

    nome = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nome do Grupo'
    )

    descricao = models.TextField(
        blank=True,
        verbose_name='Descrição'
    )

    cor = models.CharField(
        max_length=7,
        default='#28a745',
        verbose_name='Cor',
        help_text='Cor em hexadecimal (ex: #28a745)'
    )

    icone = models.CharField(
        max_length=50,
        default='fa-users',
        verbose_name='Ícone',
        help_text='Classe do ícone Font Awesome (ex: fa-users)'
    )

    ativo = models.BooleanField(
        default=True,
        verbose_name='Ativo'
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )

    atualizado_em = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizado em'
    )

    class Meta:
        verbose_name = 'Grupo'
        verbose_name_plural = 'Grupos'
        ordering = ['nome']

    def __str__(self):
        return self.nome

    def total_inscritos(self):
        """Retorna o total de usuários inscritos no grupo"""
        return self.inscricoes.filter(ativo=True).count()

    def total_notificacoes(self):
        """Retorna o total de notificações enviadas para este grupo"""
        return self.notificacoes.count()


class Notificacao(models.Model):
    """
    Modelo para notificações enviadas pelos professores.
    Uma notificação pode ser enviada para múltiplos grupos.
    """

    class Prioridade(models.TextChoices):
        BAIXA = 'BAIXA', 'Baixa'
        NORMAL = 'NORMAL', 'Normal'
        ALTA = 'ALTA', 'Alta'
        URGENTE = 'URGENTE', 'Urgente'

    titulo = models.CharField(
        max_length=200,
        verbose_name='Título'
    )

    conteudo = models.TextField(
        verbose_name='Conteúdo'
    )

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notificacoes_enviadas',
        verbose_name='Autor'
    )

    grupos = models.ManyToManyField(
        Grupo,
        related_name='notificacoes',
        verbose_name='Grupos Destinatários'
    )

    prioridade = models.CharField(
        max_length=10,
        choices=Prioridade.choices,
        default=Prioridade.NORMAL,
        verbose_name='Prioridade'
    )

    publicada = models.BooleanField(
        default=True,
        verbose_name='Publicada',
        help_text='Se desmarcado, a notificação ficará como rascunho'
    )

    data_publicacao = models.DateTimeField(
        default=timezone.now,
        verbose_name='Data de Publicação'
    )

    criada_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criada em'
    )

    atualizada_em = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizada em'
    )

    class Meta:
        verbose_name = 'Notificação'
        verbose_name_plural = 'Notificações'
        ordering = ['-data_publicacao']

    def __str__(self):
        return f"{self.titulo} - {self.autor.get_full_name()}"

    def total_destinatarios(self):
        """Retorna o total de usuários que receberão esta notificação"""
        from .models import Inscricao
        grupos_ids = self.grupos.values_list('id', flat=True)
        return Inscricao.objects.filter(
            grupo_id__in=grupos_ids,
            ativo=True
        ).values('usuario').distinct().count()

    def get_prioridade_badge_class(self):
        """Retorna a classe CSS do badge baseado na prioridade"""
        classes = {
            self.Prioridade.BAIXA: 'bg-secondary',
            self.Prioridade.NORMAL: 'bg-info',
            self.Prioridade.ALTA: 'bg-warning',
            self.Prioridade.URGENTE: 'bg-danger',
        }
        return classes.get(self.prioridade, 'bg-secondary')


class Anexo(models.Model):
    """
    Modelo para anexos de notificações.
    Suporta arquivos, imagens, documentos, etc.
    """

    notificacao = models.ForeignKey(
        Notificacao,
        on_delete=models.CASCADE,
        related_name='anexos',
        verbose_name='Notificação'
    )

    arquivo = models.FileField(
        upload_to='notificacoes/anexos/%Y/%m/%d/',
        verbose_name='Arquivo'
    )

    nome_original = models.CharField(
        max_length=255,
        verbose_name='Nome Original',
        blank=True
    )

    tamanho = models.PositiveIntegerField(
        verbose_name='Tamanho (bytes)',
        null=True,
        blank=True
    )

    tipo_arquivo = models.CharField(
        max_length=100,
        verbose_name='Tipo de Arquivo',
        blank=True
    )

    enviado_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Enviado em'
    )

    class Meta:
        verbose_name = 'Anexo'
        verbose_name_plural = 'Anexos'
        ordering = ['enviado_em']

    def __str__(self):
        return f"{self.nome_original or self.arquivo.name}"

    def save(self, *args, **kwargs):
        """Salva informações do arquivo automaticamente"""
        if self.arquivo:
            if not self.nome_original:
                self.nome_original = self.arquivo.name
            if not self.tamanho:
                self.tamanho = self.arquivo.size
        super().save(*args, **kwargs)

    def get_tamanho_formatado(self):
        """Retorna o tamanho do arquivo formatado"""
        if not self.tamanho:
            return "Desconhecido"

        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.tamanho < 1024.0:
                return f"{self.tamanho:.1f} {unit}"
            self.tamanho /= 1024.0
        return f"{self.tamanho:.1f} TB"

    def get_icone(self):
        """Retorna o ícone apropriado baseado no tipo de arquivo"""
        if not self.tipo_arquivo:
            return 'fa-file'

        tipo = self.tipo_arquivo.lower()

        if 'image' in tipo:
            return 'fa-file-image'
        elif 'pdf' in tipo:
            return 'fa-file-pdf'
        elif 'word' in tipo or 'document' in tipo:
            return 'fa-file-word'
        elif 'excel' in tipo or 'spreadsheet' in tipo:
            return 'fa-file-excel'
        elif 'powerpoint' in tipo or 'presentation' in tipo:
            return 'fa-file-powerpoint'
        elif 'video' in tipo:
            return 'fa-file-video'
        elif 'audio' in tipo:
            return 'fa-file-audio'
        elif 'zip' in tipo or 'compressed' in tipo:
            return 'fa-file-archive'
        else:
            return 'fa-file'


class Inscricao(models.Model):
    """
    Modelo para inscrição de usuários em grupos.
    Relacionamento many-to-many entre User e Grupo.
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='inscricoes',
        verbose_name='Usuário'
    )

    grupo = models.ForeignKey(
        Grupo,
        on_delete=models.CASCADE,
        related_name='inscricoes',
        verbose_name='Grupo'
    )

    ativo = models.BooleanField(
        default=True,
        verbose_name='Ativo'
    )

    inscrito_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Inscrito em'
    )

    atualizado_em = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizado em'
    )

    class Meta:
        verbose_name = 'Inscrição'
        verbose_name_plural = 'Inscrições'
        ordering = ['-inscrito_em']
        unique_together = ['usuario', 'grupo']

    def __str__(self):
        return f"{self.usuario.get_full_name() or self.usuario.username} - {self.grupo.nome}"


class LeituraNotificacao(models.Model):
    """
    Modelo para rastrear quais notificações foram lidas por quais usuários.
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leituras',
        verbose_name='Usuário'
    )

    notificacao = models.ForeignKey(
        Notificacao,
        on_delete=models.CASCADE,
        related_name='leituras',
        verbose_name='Notificação'
    )

    lida_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Lida em'
    )

    class Meta:
        verbose_name = 'Leitura de Notificação'
        verbose_name_plural = 'Leituras de Notificações'
        ordering = ['-lida_em']
        unique_together = ['usuario', 'notificacao']

    def __str__(self):
        return f"{self.usuario.username} leu '{self.notificacao.titulo}'"
