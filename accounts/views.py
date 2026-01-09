from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import User


def login_view(request):
    """
    View de login que autentica o usuário.
    """
    if request.user.is_authenticated:
        return redirect('accounts:redirect_after_login')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Bem-vindo(a), {user.get_full_name() or user.username}!')
            return redirect('accounts:redirect_after_login')
        else:
            messages.error(request, 'Usuário ou senha inválidos.')

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    """
    View de logout que desloga o usuário.
    """
    logout(request)
    messages.info(request, 'Você saiu do sistema.')
    return redirect('accounts:login')


@login_required
def redirect_after_login(request):
    """
    Redireciona o usuário para a página apropriada baseado no tipo de usuário.
    - ADMIN/Professor -> Painel Administrativo
    - STUDENT/Aluno -> Portal do Aluno
    """
    user = request.user

    if user.is_admin_user():
        return redirect('admin_panel:dashboard')
    elif user.is_student_user():
        return redirect('student_portal:home')
    else:
        # Fallback caso o tipo não esteja definido
        messages.warning(request, 'Tipo de usuário não definido. Entre em contato com o administrador.')
        return redirect('accounts:login')
