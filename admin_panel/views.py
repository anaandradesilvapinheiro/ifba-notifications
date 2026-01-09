from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from django.db import transaction
from notifications.models import Grupo, Notificacao, Inscricao, LeituraNotificacao, Anexo
from accounts.models import User
from notification_channels.services import notification_service
import csv
import io


def user_is_admin(user):
    """Verifica se o usuário é admin"""
    return user.is_authenticated and user.is_admin_user()


@login_required
def dashboard(request):
    """
    Dashboard principal do painel administrativo para professores.
    Exibe estatísticas e acesso rápido às funcionalidades.
    """
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado. Apenas professores/administradores podem acessar esta área.')
        return redirect('student_portal:home')

    # Estatísticas gerais
    total_grupos = Grupo.objects.filter(ativo=True).count()
    total_notificacoes = Notificacao.objects.filter(autor=request.user).count()
    total_alunos = User.objects.filter(user_type=User.UserType.STUDENT).count()
    total_inscricoes = Inscricao.objects.filter(ativo=True).count()

    # Notificações recentes do professor
    notificacoes_recentes = Notificacao.objects.filter(
        autor=request.user
    ).select_related('autor').prefetch_related('grupos').order_by('-criada_em')[:5]

    # Grupos mais populares
    grupos_populares = Grupo.objects.filter(ativo=True).annotate(
        total_inscritos=Count('inscricoes', filter=Q(inscricoes__ativo=True))
    ).order_by('-total_inscritos')[:5]

    context = {
        'title': 'Painel Administrativo - IFBA Notificações',
        'total_grupos': total_grupos,
        'total_notificacoes': total_notificacoes,
        'total_alunos': total_alunos,
        'total_inscricoes': total_inscricoes,
        'notificacoes_recentes': notificacoes_recentes,
        'grupos_populares': grupos_populares,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@login_required
def listar_notificacoes(request):
    """Lista todas as notificações do professor"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    notificacoes = Notificacao.objects.filter(
        autor=request.user
    ).select_related('autor').prefetch_related('grupos', 'anexos').annotate(
        total_leituras=Count('leituras')
    ).order_by('-criada_em')

    context = {
        'title': 'Minhas Notificações - IFBA',
        'notificacoes': notificacoes,
    }
    return render(request, 'admin_panel/listar_notificacoes.html', context)


@login_required
def criar_notificacao(request):
    """Cria uma nova notificação"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        conteudo = request.POST.get('conteudo')
        prioridade = request.POST.get('prioridade', Notificacao.Prioridade.NORMAL)
        publicada = request.POST.get('publicada') == 'on'
        enviar_email = request.POST.get('enviar_email') == 'on'
        grupos_ids = request.POST.getlist('grupos')

        if not titulo or not conteudo:
            messages.error(request, 'Título e conteúdo são obrigatórios.')
        elif not grupos_ids:
            messages.error(request, 'Selecione pelo menos um grupo destinatário.')
        else:
            # Criar notificação
            notificacao = Notificacao.objects.create(
                titulo=titulo,
                conteudo=conteudo,
                autor=request.user,
                prioridade=prioridade,
                publicada=publicada,
                data_publicacao=timezone.now() if publicada else timezone.now()
            )

            # Adicionar grupos
            notificacao.grupos.set(grupos_ids)

            # Processar anexos
            arquivos = request.FILES.getlist('anexos')
            for arquivo in arquivos:
                Anexo.objects.create(
                    notificacao=notificacao,
                    arquivo=arquivo,
                    nome_original=arquivo.name,
                    tamanho=arquivo.size,
                    tipo_arquivo=arquivo.content_type
                )

            status = 'publicada' if publicada else 'salva como rascunho'
            messages.success(request, f'Notificação "{titulo}" {status} com sucesso!')

            # Enviar por email se solicitado e publicada
            if enviar_email and publicada:
                try:
                    resultado = notification_service.send_notification(
                        notificacao=notificacao,
                        canais=['EMAIL']
                    )

                    if 'EMAIL' in resultado['canais']:
                        email_result = resultado['canais']['EMAIL']
                        if email_result.get('sucesso', 0) > 0:
                            messages.success(
                                request,
                                f"Emails enviados: {email_result['sucesso']} de {email_result['total']} destinatários"
                            )
                        if email_result.get('falhas', 0) > 0:
                            messages.warning(
                                request,
                                f"Falhas no envio: {email_result['falhas']} emails não foram enviados"
                            )
                except Exception as e:
                    messages.error(request, f'Erro ao enviar emails: {str(e)}')

            return redirect('admin_panel:listar_notificacoes')

    grupos = Grupo.objects.filter(ativo=True)

    context = {
        'title': 'Criar Notificação - IFBA',
        'grupos': grupos,
    }
    return render(request, 'admin_panel/criar_notificacao.html', context)


@login_required
def editar_notificacao(request, notificacao_id):
    """Edita uma notificação existente"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    notificacao = get_object_or_404(Notificacao, id=notificacao_id, autor=request.user)

    if request.method == 'POST':
        notificacao.titulo = request.POST.get('titulo')
        notificacao.conteudo = request.POST.get('conteudo')
        notificacao.prioridade = request.POST.get('prioridade', Notificacao.Prioridade.NORMAL)
        notificacao.publicada = request.POST.get('publicada') == 'on'
        enviar_email = request.POST.get('enviar_email') == 'on'
        grupos_ids = request.POST.getlist('grupos')

        if not notificacao.titulo or not notificacao.conteudo:
            messages.error(request, 'Título e conteúdo são obrigatórios.')
        elif not grupos_ids:
            messages.error(request, 'Selecione pelo menos um grupo destinatário.')
        else:
            notificacao.save()
            notificacao.grupos.set(grupos_ids)

            # Processar novos anexos
            arquivos = request.FILES.getlist('anexos')
            for arquivo in arquivos:
                Anexo.objects.create(
                    notificacao=notificacao,
                    arquivo=arquivo,
                    nome_original=arquivo.name,
                    tamanho=arquivo.size,
                    tipo_arquivo=arquivo.content_type
                )

            messages.success(request, f'Notificação "{notificacao.titulo}" atualizada com sucesso!')

            # Enviar por email se solicitado e publicada
            if enviar_email and notificacao.publicada:
                try:
                    resultado = notification_service.send_notification(
                        notificacao=notificacao,
                        canais=['EMAIL']
                    )

                    if 'EMAIL' in resultado['canais']:
                        email_result = resultado['canais']['EMAIL']
                        if email_result.get('sucesso', 0) > 0:
                            messages.success(
                                request,
                                f"Emails enviados: {email_result['sucesso']} de {email_result['total']} destinatários"
                            )
                        if email_result.get('falhas', 0) > 0:
                            messages.warning(
                                request,
                                f"Falhas no envio: {email_result['falhas']} emails não foram enviados"
                            )
                except Exception as e:
                    messages.error(request, f'Erro ao enviar emails: {str(e)}')

            return redirect('admin_panel:listar_notificacoes')

    grupos = Grupo.objects.filter(ativo=True)

    context = {
        'title': f'Editar: {notificacao.titulo} - IFBA',
        'notificacao': notificacao,
        'grupos': grupos,
    }
    return render(request, 'admin_panel/editar_notificacao.html', context)


@login_required
def deletar_notificacao(request, notificacao_id):
    """Deleta uma notificação"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    if request.method != 'POST':
        return redirect('admin_panel:listar_notificacoes')

    notificacao = get_object_or_404(Notificacao, id=notificacao_id, autor=request.user)
    titulo = notificacao.titulo
    notificacao.delete()

    messages.success(request, f'Notificação "{titulo}" deletada com sucesso!')
    return redirect('admin_panel:listar_notificacoes')


@login_required
def deletar_anexo(request, anexo_id):
    """Deleta um anexo"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    if request.method != 'POST':
        return redirect('admin_panel:listar_notificacoes')

    anexo = get_object_or_404(Anexo, id=anexo_id, notificacao__autor=request.user)
    notificacao_id = anexo.notificacao.id
    anexo.delete()

    messages.success(request, 'Anexo deletado com sucesso!')
    return redirect('admin_panel:editar_notificacao', notificacao_id=notificacao_id)


@login_required
def importar_alunos(request):
    """Importa alunos a partir de um arquivo CSV"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    if request.method == 'POST':
        csv_file = request.FILES.get('csv_file')

        if not csv_file:
            messages.error(request, 'Por favor, selecione um arquivo CSV.')
            return redirect('admin_panel:importar_alunos')

        if not csv_file.name.endswith('.csv'):
            messages.error(request, 'O arquivo deve ser um CSV (.csv).')
            return redirect('admin_panel:importar_alunos')

        try:
            # Ler arquivo CSV
            decoded_file = csv_file.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            csv_reader = csv.DictReader(io_string)

            # Validar cabeçalhos
            required_fields = ['nome', 'email', 'matricula']
            if not all(field in csv_reader.fieldnames for field in required_fields):
                messages.error(
                    request,
                    f'O CSV deve conter as colunas: {", ".join(required_fields)}'
                )
                return redirect('admin_panel:importar_alunos')

            # Processar linhas
            criados = 0
            atualizados = 0
            erros = []

            with transaction.atomic():
                for row_num, row in enumerate(csv_reader, start=2):  # start=2 porque linha 1 é cabeçalho
                    try:
                        # Validar dados
                        nome = row.get('nome', '').strip()
                        email = row.get('email', '').strip()
                        matricula = row.get('matricula', '').strip()

                        if not nome or not email or not matricula:
                            erros.append(f'Linha {row_num}: Dados incompletos')
                            continue

                        # Separar nome em first_name e last_name
                        nome_parts = nome.split(maxsplit=1)
                        first_name = nome_parts[0]
                        last_name = nome_parts[1] if len(nome_parts) > 1 else ''

                        # Verificar se usuário já existe (por email ou matrícula)
                        usuario_existente = User.objects.filter(
                            Q(email=email) | Q(matricula=matricula)
                        ).first()

                        if usuario_existente:
                            # Atualizar usuário existente
                            usuario_existente.first_name = first_name
                            usuario_existente.last_name = last_name
                            usuario_existente.email = email
                            usuario_existente.matricula = matricula
                            usuario_existente.user_type = User.UserType.STUDENT
                            usuario_existente.save()
                            atualizados += 1
                        else:
                            # Criar novo usuário
                            # Username = matrícula (mais intuitivo para alunos)
                            username = matricula

                            # Criar usuário com senha = matrícula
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

                    except Exception as e:
                        erros.append(f'Linha {row_num}: {str(e)}')

            # Mensagens de resultado
            if criados > 0:
                messages.success(request, f'✅ {criados} aluno(s) criado(s) com sucesso!')

            if atualizados > 0:
                messages.info(request, f'ℹ️ {atualizados} aluno(s) atualizado(s).')

            if erros:
                messages.warning(
                    request,
                    f'⚠️ {len(erros)} erro(s) encontrado(s):<br>' + '<br>'.join(erros[:10])
                )

            if criados == 0 and atualizados == 0 and not erros:
                messages.warning(request, 'Nenhum aluno foi importado.')

        except Exception as e:
            messages.error(request, f'Erro ao processar arquivo CSV: {str(e)}')

        return redirect('admin_panel:importar_alunos')

    # GET - Exibir formulário
    # Estatísticas
    from datetime import date
    total_alunos = User.objects.filter(user_type=User.UserType.STUDENT).count()
    alunos_ativos = User.objects.filter(
        user_type=User.UserType.STUDENT,
        is_active=True
    ).count()
    alunos_recentes = User.objects.filter(
        user_type=User.UserType.STUDENT,
        date_joined__date=date.today()
    ).count()

    context = {
        'title': 'Importar Alunos - IFBA',
        'total_alunos': total_alunos,
        'alunos_ativos': alunos_ativos,
        'alunos_recentes': alunos_recentes,
    }
    return render(request, 'admin_panel/importar_alunos.html', context)


@login_required
def download_csv_exemplo(request):
    """Gera e retorna um arquivo CSV de exemplo para importação de alunos"""
    if not user_is_admin(request.user):
        messages.error(request, 'Acesso negado.')
        return redirect('student_portal:home')

    from django.http import HttpResponse

    # Criar resposta HTTP com tipo CSV
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="exemplo_importacao_alunos.csv"'

    # Adicionar BOM para UTF-8 (ajuda Excel a reconhecer encoding)
    response.write('\ufeff')

    # Criar writer CSV
    writer = csv.writer(response)

    # Escrever cabeçalho
    writer.writerow(['nome', 'email', 'matricula'])

    # Escrever linhas de exemplo
    writer.writerow(['João Silva', 'joao.silva@ifba.edu.br', '20231001'])
    writer.writerow(['Maria Santos', 'maria.santos@ifba.edu.br', '20231002'])
    writer.writerow(['Pedro Oliveira', 'pedro.oliveira@ifba.edu.br', '20231003'])
    writer.writerow(['Ana Costa', 'ana.costa@ifba.edu.br', '20231004'])
    writer.writerow(['Carlos Souza', 'carlos.souza@ifba.edu.br', '20231005'])

    return response
