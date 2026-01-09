# Sistema de Autenticação - IFBA Notificações

## 📋 Visão Geral

O sistema de autenticação foi implementado com modelo customizado de usuário que diferencia entre dois tipos:
- **ADMIN** (Administrador/Professor)
- **STUDENT** (Aluno)

## 🔐 Modelo de Usuário Customizado

### Campos Adicionais
- `user_type`: Tipo de usuário (ADMIN ou STUDENT)
- `matricula`: Matrícula do aluno ou SIAPE do professor
- `telefone`: Telefone de contato

### Métodos Úteis
- `is_admin_user()`: Verifica se é administrador/professor
- `is_student_user()`: Verifica se é aluno

## 🚀 Fluxo de Autenticação

### 1. Login
- URL: `/accounts/login/`
- Template: `accounts/login.html`
- View: `accounts.views.login_view`

### 2. Redirecionamento Automático
Após o login, o usuário é redirecionado automaticamente baseado no tipo:

```python
ADMIN (Professor) → /painel/ (Dashboard Administrativo)
STUDENT (Aluno)   → /portal/ (Portal do Aluno)
```

### 3. Logout
- URL: `/accounts/logout/`
- View: `accounts.views.logout_view`
- Redireciona para: `/accounts/login/`

## 👥 Usuários de Teste

### Administrador/Superusuário
```
Usuário: admin
Senha: admin123
Tipo: ADMIN
Acesso: Painel Administrativo + Django Admin (/admin/)
```

### Professor
```
Usuário: professor
Senha: prof123
Tipo: ADMIN
Acesso: Painel Administrativo
```

### Aluno
```
Usuário: aluno
Senha: aluno123
Tipo: STUDENT
Acesso: Portal do Aluno
```

## 🛣️ Estrutura de URLs

```
/                           → Redireciona para login
/accounts/login/            → Página de login
/accounts/logout/           → Logout
/accounts/redirect/         → Redirecionamento baseado no tipo
/painel/                    → Dashboard Administrativo (requer ADMIN)
/portal/                    → Portal do Aluno (requer STUDENT)
/admin/                     → Django Admin (requer superuser)
```

## 🎨 Interface de Login

A página de login possui:
- Design responsivo com Bootstrap 5
- Gradiente verde (cores do IFBA)
- Ícones Font Awesome
- Informações sobre credenciais
- Validação de formulário

## 🔧 Configurações (settings.py)

```python
# Modelo customizado de usuário
AUTH_USER_MODEL = 'accounts.User'

# URLs de autenticação
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'accounts:redirect_after_login'
LOGOUT_REDIRECT_URL = 'accounts:login'
```

## 📱 Navbar Dinâmica

A navbar do template base (`templates/base.html`) exibe:

### Para usuários autenticados:
- Nome completo do usuário
- Tipo de usuário (no dropdown)
- Link para o painel apropriado (Admin ou Portal)
- Opção de logout

### Para usuários não autenticados:
- Botão "Entrar"

## 🔒 Proteção de Rotas

Todas as views dos apps `admin_panel` e `student_portal` usam o decorator `@login_required`:

```python
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    # View protegida
    pass
```

## 📝 Como Criar Novos Usuários

### Via Django Admin
1. Acesse `/admin/` com o superusuário
2. Vá em "Usuários" → "Adicionar usuário"
3. Preencha os campos obrigatórios
4. Selecione o tipo de usuário (ADMIN ou STUDENT)

### Via Script Python
```python
from accounts.models import User

# Criar professor
professor = User.objects.create_user(
    username='novo_professor',
    password='senha123',
    user_type=User.UserType.ADMIN,
    first_name='Nome',
    last_name='Sobrenome',
    email='email@ifba.edu.br',
    matricula='SIAPE12345'
)

# Criar aluno
aluno = User.objects.create_user(
    username='novo_aluno',
    password='senha123',
    user_type=User.UserType.STUDENT,
    first_name='Nome',
    last_name='Sobrenome',
    email='email@ifba.edu.br',
    matricula='20241234567'
)
```

### Via Comando Django
```bash
uv run python manage.py createsuperuser
```

## 🧪 Testando o Sistema

1. **Iniciar o servidor:**
   ```bash
   uv run python manage.py runserver
   ```

2. **Acessar a aplicação:**
   ```
   http://localhost:8000
   ```

3. **Fazer login com diferentes usuários:**
   - Login como `admin` → Vai para `/painel/`
   - Login como `aluno` → Vai para `/portal/`

## 📂 Estrutura de Arquivos

```
accounts/
├── migrations/
│   └── 0001_initial.py
├── templates/
│   └── accounts/
│       └── login.html
├── __init__.py
├── admin.py          # Configuração do Django Admin
├── models.py         # Modelo User customizado
├── urls.py           # URLs do app
└── views.py          # Views de autenticação

create_test_users.py  # Script para criar usuários de teste
```

## 🔄 Próximos Passos

- [ ] Implementar recuperação de senha
- [ ] Adicionar página de perfil do usuário
- [ ] Implementar registro de novos usuários
- [ ] Adicionar autenticação de dois fatores (2FA)
- [ ] Integrar com sistema LDAP/Active Directory do IFBA
- [ ] Adicionar logs de auditoria de login

## 🐛 Troubleshooting

### Erro: "User matching query does not exist"
- Certifique-se de que executou as migrações: `uv run python manage.py migrate`
- Crie usuários de teste: `uv run python create_test_users.py`

### Erro: "CSRF verification failed"
- Certifique-se de que o template de login inclui `{% csrf_token %}`

### Redirecionamento não funciona
- Verifique se o usuário tem o campo `user_type` definido
- Verifique as URLs em `settings.py`

