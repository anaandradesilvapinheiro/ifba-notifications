# Estrutura do Projeto IFBA Notificações

## Visão Geral
Sistema de notificações para o Instituto Federal de Educação, Ciência e Tecnologia da Bahia (IFBA), desenvolvido com Django para automatizar a comunicação com a comunidade acadêmica.

## Estrutura de Apps

### 1. `admin_panel` - Painel Administrativo
**Propósito**: Interface para professores e coordenadores gerenciarem notificações

**Funcionalidades Planejadas**:
- Criar e enviar notificações
- Gerenciar tópicos de notificação
- Visualizar histórico de notificações enviadas
- Estatísticas de engajamento
- Gerenciar destinatários

**Rotas**:
- `/painel/` - Dashboard principal
- `/painel/notificacoes/criar/` - Criar nova notificação
- `/painel/topicos/` - Gerenciar tópicos
- `/painel/historico/` - Histórico de notificações

### 2. `student_portal` - Portal do Aluno
**Propósito**: Interface para alunos visualizarem notificações e gerenciarem inscrições

**Funcionalidades Planejadas**:
- Visualizar notificações recentes
- Gerenciar inscrições em tópicos
- Marcar notificações como lidas
- Filtrar notificações por tópico
- Acessar informações acadêmicas (horários, matrículas, eventos)

**Rotas**:
- `/` - Página inicial do portal
- `/notificacoes/` - Lista de notificações
- `/topicos/` - Gerenciar inscrições em tópicos
- `/perfil/` - Perfil do usuário

## Estrutura de Diretórios

```
ifba-notifications/
├── admin_panel/                 # App do painel administrativo
│   ├── templates/
│   │   └── admin_panel/
│   │       └── dashboard.html
│   ├── static/
│   │   └── admin_panel/
│   │       ├── css/
│   │       ├── js/
│   │       └── img/
│   ├── models.py               # Modelos de dados
│   ├── views.py                # Views do painel
│   ├── urls.py                 # Rotas do painel
│   └── admin.py                # Configuração do Django Admin
│
├── student_portal/             # App do portal do aluno
│   ├── templates/
│   │   └── student_portal/
│   │       └── home.html
│   ├── static/
│   │   └── student_portal/
│   │       ├── css/
│   │       ├── js/
│   │       └── img/
│   ├── models.py               # Modelos de dados
│   ├── views.py                # Views do portal
│   ├── urls.py                 # Rotas do portal
│   └── admin.py                # Configuração do Django Admin
│
├── templates/                  # Templates globais
│   └── base.html              # Template base
│
├── ifba_notifications/         # Configurações do projeto
│   ├── settings.py            # Configurações Django
│   ├── urls.py                # URLs principais
│   └── wsgi.py                # WSGI config
│
├── manage.py                   # Utilitário Django
└── pyproject.toml             # Dependências do projeto
```

## Tecnologias Utilizadas

- **Django 5.2.8**: Framework web principal
- **Python 3.13+**: Linguagem de programação
- **Bootstrap 5.3**: Framework CSS para interface responsiva
- **Font Awesome 6.4**: Ícones
- **SQLite**: Banco de dados (desenvolvimento)

## Configurações

### Idioma e Timezone
- **Idioma**: Português do Brasil (`pt-br`)
- **Timezone**: `America/Bahia`

### Apps Instalados
- `admin_panel`: Painel administrativo
- `student_portal`: Portal do aluno

## Próximos Passos

1. **Modelagem de Dados**:
   - Modelo de Notificação
   - Modelo de Tópico
   - Modelo de Inscrição (relacionamento User-Tópico)
   - Extensão do modelo de User (Professor/Aluno)

2. **Autenticação**:
   - Sistema de login/logout
   - Diferenciação entre professores e alunos
   - Permissões de acesso

3. **Funcionalidades Core**:
   - CRUD de notificações
   - CRUD de tópicos
   - Sistema de inscrição em tópicos
   - Envio de notificações (email, push, etc.)

4. **Integração com IA**:
   - Chatbot para atendimento automático
   - Sugestões inteligentes de tópicos
   - Análise de engajamento

## Como Executar

```bash
# Instalar dependências
uv sync

# Executar migrações
uv run python manage.py migrate

# Criar superusuário
uv run python manage.py createsuperuser

# Executar servidor de desenvolvimento
uv run python manage.py runserver
```

## Acessos

- **Portal do Aluno**: http://localhost:8000/
- **Painel Administrativo**: http://localhost:8000/painel/
- **Django Admin**: http://localhost:8000/admin/

