from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Exists, OuterRef
from notifications.models import Grupo, Notificacao, Inscricao, LeituraNotificacao


@login_required
def home(request):
    """
    Página inicial do portal do aluno.
    Exibe notificações recentes e grupos inscritos.
    """
    user = request.user

    # Buscar grupos do usuário
    inscricoes = Inscricao.objects.filter(
        usuario=user,
        ativo=True
    ).select_related('grupo')

    grupos_ids = inscricoes.values_list('grupo_id', flat=True)

    # Buscar notificações dos grupos do usuário
    notificacoes = Notificacao.objects.filter(
        grupos__id__in=grupos_ids,
        publicada=True
    ).distinct().select_related('autor').prefetch_related('grupos', 'anexos')

    # Anotar se foi lida
    notificacoes = notificacoes.annotate(
        foi_lida=Exists(
            LeituraNotificacao.objects.filter(
                usuario=user,
                notificacao=OuterRef('pk')
            )
        )
    ).order_by('-data_publicacao')[:10]

    # Contar notificações não lidas
    lidas_ids = LeituraNotificacao.objects.filter(
        usuario=user
    ).values_list('notificacao_id', flat=True)

    total_nao_lidas = Notificacao.objects.filter(
        grupos__id__in=grupos_ids,
        publicada=True
    ).exclude(id__in=lidas_ids).distinct().count()

    context = {
        'title': 'Portal do Aluno - IFBA Notificações',
        'inscricoes': inscricoes,
        'notificacoes': notificacoes,
        'total_nao_lidas': total_nao_lidas,
    }
    return render(request, 'student_portal/home.html', context)


@login_required
def notificacao_detalhes(request, notificacao_id):
    """
    Exibe detalhes de uma notificação e marca como lida.
    """
    user = request.user

    # Buscar grupos do usuário
    grupos_ids = Inscricao.objects.filter(
        usuario=user,
        ativo=True
    ).values_list('grupo_id', flat=True)

    # Buscar notificação
    notificacao = get_object_or_404(
        Notificacao.objects.filter(
            grupos__id__in=grupos_ids,
            publicada=True
        ).distinct().select_related('autor').prefetch_related('grupos', 'anexos'),
        id=notificacao_id
    )

    # Marcar como lida
    LeituraNotificacao.objects.get_or_create(
        usuario=user,
        notificacao=notificacao
    )

    context = {
        'title': f'{notificacao.titulo} - IFBA Notificações',
        'notificacao': notificacao,
    }
    return render(request, 'student_portal/notificacao_detalhes.html', context)


@login_required
def meus_grupos(request):
    """
    Exibe e gerencia grupos do usuário.
    """
    user = request.user

    # Grupos inscritos
    inscricoes = Inscricao.objects.filter(
        usuario=user
    ).select_related('grupo').annotate(
        total_notificacoes=Count('grupo__notificacoes')
    )

    # Grupos disponíveis (não inscritos)
    grupos_inscritos_ids = inscricoes.filter(ativo=True).values_list('grupo_id', flat=True)
    grupos_disponiveis = Grupo.objects.filter(
        ativo=True
    ).exclude(id__in=grupos_inscritos_ids).annotate(
        total_inscritos=Count('inscricoes', filter=Q(inscricoes__ativo=True))
    )

    context = {
        'title': 'Meus Grupos - IFBA Notificações',
        'inscricoes': inscricoes,
        'grupos_disponiveis': grupos_disponiveis,
    }
    return render(request, 'student_portal/meus_grupos.html', context)


@login_required
def inscrever_grupo(request, grupo_id):
    """
    Inscreve o usuário em um grupo.
    """
    if request.method != 'POST':
        return redirect('student_portal:meus_grupos')

    user = request.user
    grupo = get_object_or_404(Grupo, id=grupo_id, ativo=True)

    # Criar ou reativar inscrição
    inscricao, created = Inscricao.objects.get_or_create(
        usuario=user,
        grupo=grupo,
        defaults={'ativo': True}
    )

    if not created and not inscricao.ativo:
        inscricao.ativo = True
        inscricao.save()
        messages.success(request, f'Você foi reinscrito no grupo "{grupo.nome}"!')
    elif created:
        messages.success(request, f'Você foi inscrito no grupo "{grupo.nome}"!')
    else:
        messages.info(request, f'Você já está inscrito no grupo "{grupo.nome}".')

    return redirect('student_portal:meus_grupos')


@login_required
def desinscrever_grupo(request, grupo_id):
    """
    Desinscreve o usuário de um grupo.
    """
    if request.method != 'POST':
        return redirect('student_portal:meus_grupos')

    user = request.user
    grupo = get_object_or_404(Grupo, id=grupo_id)

    try:
        inscricao = Inscricao.objects.get(usuario=user, grupo=grupo)
        inscricao.ativo = False
        inscricao.save()
        messages.success(request, f'Você foi desinscrito do grupo "{grupo.nome}".')
    except Inscricao.DoesNotExist:
        messages.error(request, 'Você não está inscrito neste grupo.')

    return redirect('student_portal:meus_grupos')
