# 🎓 Sistema de Notificações IFBA

Sistema completo de notificações para o Instituto Federal da Bahia (IFBA), desenvolvido com Django.

## ✨ Funcionalidades Implementadas

### 🔐 Sistema de Autenticação
- ✅ Login/Logout unificado
- ✅ Redirecionamento inteligente baseado no tipo de usuário
- ✅ Dois tipos de usuário: **ADMIN** (Professores) e **STUDENT** (Alunos)
- ✅ Proteção de rotas com `@login_required`

### 👨‍🏫 Painel Administrativo (Professores)
- ✅ **Dashboard** com estatísticas em tempo real
  - Total de notificações criadas
  - Total de grupos ativos
  - Total de alunos cadastrados
  - Total de inscrições ativas
  - Notificações recentes
  - Grupos mais populares

- ✅ **CRUD Completo de Notificações**
  - Criar notificações com título, conteúdo e prioridade
  - Enviar para múltiplos grupos simultaneamente
  - Anexar múltiplos arquivos (PDFs, imagens, documentos, etc)
  - Salvar como rascunho ou publicar imediatamente
  - Editar notificações existentes
  - Deletar notificações e anexos
  - Visualizar total de leituras

- ✅ **Prioridades de Notificação**
  - BAIXA (badge cinza)
  - NORMAL (badge azul)
  - ALTA (badge laranja)
  - URGENTE (badge vermelho)

### 👨‍🎓 Portal do Aluno
- ✅ **Home** com notificações recentes
  - Lista de notificações dos grupos inscritos
  - Indicador visual de notificações não lidas
  - Contador de notificações não lidas
  - Badges de prioridade
  - Informações de grupos e autor
  - Indicador de anexos

- ✅ **Detalhes da Notificação**
  - Visualização completa do conteúdo
  - Download de anexos
  - Marcação automática como lida
  - Informações do autor e data

- ✅ **Gerenciamento de Grupos**
  - Visualizar grupos inscritos
  - Inscrever-se em novos grupos
  - Desinscrever-se de grupos
  - Reativar inscrições antigas
  - Estatísticas de cada grupo

### 📊 Modelos de Dados

#### **Grupo**
- Nome, descrição, cor e ícone personalizados
- Status ativo/inativo
- Métodos: `total_inscritos()`, `total_notificacoes()`

#### **Notificacao**
- Título, conteúdo, autor, prioridade
- Relacionamento many-to-many com grupos
- Status publicada/rascunho
- Data de criação e publicação
- Métodos: `total_destinatarios()`, `get_prioridade_badge_class()`

#### **Anexo**
- Upload organizado por data (YYYY/MM/DD)
- Suporte a múltiplos tipos de arquivo
- Métodos: `get_tamanho_formatado()`, `get_icone()`

#### **Inscricao**
- Relacionamento many-to-many entre User e Grupo
- Soft delete (campo `ativo`)
- Data de inscrição

#### **LeituraNotificacao**
- Rastreamento de leituras
- Data de leitura
- Relacionamento com User e Notificacao

## 🎨 Interface

### Design
- ✅ **Bootstrap 5.3** - Framework CSS responsivo
- ✅ **Font Awesome 6.4** - Biblioteca de ícones
- ✅ **Cores IFBA** - Verde institucional (#2d5f3f)
- ✅ **Animações CSS** - Efeitos de hover e pulse
- ✅ **Responsivo** - Mobile-friendly

### Componentes
- ✅ Navbar dinâmica com links contextuais
- ✅ Breadcrumbs para navegação
- ✅ Cards com efeitos hover
- ✅ Badges coloridos por prioridade
- ✅ Modais de confirmação
- ✅ Alertas de feedback
- ✅ Tabelas responsivas
- ✅ Formulários estilizados

## 🚀 Como Usar

### 1. Executar o Servidor
```bash
uv run python manage.py runserver
```

### 2. Acessar o Sistema
Abra o navegador em: **http://127.0.0.1:8000/**

### 3. Fazer Login

#### Usuários de Teste Disponíveis:

**Administrador:**
- Usuário: `admin`
- Senha: `admin123`
- Acesso: Painel Admin + Django Admin

**Professor:**
- Usuário: `professor`
- Senha: `prof123`
- Acesso: Painel Admin

**Aluno:**
- Usuário: `aluno`
- Senha: `aluno123`
- Acesso: Portal do Aluno

### 4. Fluxo de Uso

#### Como Professor:
1. Faça login com usuário `professor`
2. Será redirecionado para `/painel/` (Dashboard)
3. Clique em "Nova Notificação"
4. Preencha o formulário:
   - Título da notificação
   - Conteúdo completo
   - Selecione um ou mais grupos
   - Escolha a prioridade
   - Anexe arquivos (opcional)
   - Marque "Publicar imediatamente" ou salve como rascunho
5. Clique em "Criar Notificação"
6. Visualize suas notificações em "Minhas Notificações"
7. Edite ou delete notificações conforme necessário

#### Como Aluno:
1. Faça login com usuário `aluno`
2. Será redirecionado para `/portal/` (Home)
3. Veja suas notificações recentes
4. Clique em uma notificação para ver detalhes
5. Baixe anexos se houver
6. Gerencie seus grupos em "Gerenciar Grupos"
7. Inscreva-se em novos grupos ou desinscreva-se

## 📁 Estrutura do Projeto

```
ifba_notifications/
├── accounts/                    # App de autenticação
│   ├── models.py               # User customizado
│   ├── views.py                # Login/Logout
│   └── templates/
│       └── accounts/
│           └── login.html
│
├── admin_panel/                # App do painel admin
│   ├── views.py                # CRUD de notificações
│   ├── urls.py                 # Rotas do painel
│   └── templates/
│       └── admin_panel/
│           ├── dashboard.html
│           ├── listar_notificacoes.html
│           ├── criar_notificacao.html
│           └── editar_notificacao.html
│
├── student_portal/             # App do portal do aluno
│   ├── views.py                # Views do aluno
│   ├── urls.py                 # Rotas do portal
│   └── templates/
│       └── student_portal/
│           ├── home.html
│           ├── meus_grupos.html
│           └── notificacao_detalhes.html
│
├── notifications/              # App de notificações
│   ├── models.py               # 5 modelos principais
│   └── admin.py                # Django Admin config
│
├── templates/
│   └── base.html               # Template base com CSS
│
├── media/                      # Uploads de arquivos
│   └── notificacoes/
│       └── anexos/
│
├── create_test_users.py        # Script para criar usuários
├── create_sample_data.py       # Script para dados de exemplo
├── test_system.py              # Script de testes
└── manage.py
```

## 🔧 Tecnologias Utilizadas

- **Python 3.13+**
- **Django 5.2.8**
- **Bootstrap 5.3**
- **Font Awesome 6.4**
- **SQLite** (banco de dados)
- **uv** (gerenciador de pacotes)

## 📝 Dados de Exemplo

O sistema já vem com dados de exemplo criados:

### Grupos (6):
1. 📢 Avisos Gerais
2. 📚 Turma INFO 2023.1
3. 🎉 Eventos e Palestras
4. 📖 Biblioteca
5. 🏃 Esportes
6. 🎓 Coordenação

### Notificações (6):
- Bem-vindo ao Sistema de Notificações
- Reunião de Coordenação
- Nova Aula Disponível
- Evento: Semana de Tecnologia
- Prazo de Matrícula
- Manutenção do Sistema

### Inscrições:
- Aluno inscrito em 4 grupos

## 🎯 Funcionalidades Avançadas

### Query Optimization
- ✅ `select_related()` para ForeignKeys
- ✅ `prefetch_related()` para ManyToMany
- ✅ `annotate()` para agregações
- ✅ `Exists()` para verificações eficientes

### Segurança
- ✅ Proteção CSRF em formulários
- ✅ Validação de permissões
- ✅ Senhas hasheadas
- ✅ Verificação de propriedade (autor)

### UX/UI
- ✅ Mensagens de feedback
- ✅ Confirmações de ações destrutivas
- ✅ Indicadores visuais de status
- ✅ Animações suaves
- ✅ Design responsivo

## 🧪 Testes

Execute o script de testes para verificar o sistema:

```bash
python3 test_system.py
```

Isso irá verificar:
- ✅ Modelos e dados
- ✅ URLs configuradas
- ✅ Templates existentes
- ✅ Permissões de usuários
- ✅ Dados de exemplo

## 📚 Documentação Adicional

- `STRUCTURE.md` - Estrutura inicial do projeto
- `AUTHENTICATION.md` - Sistema de autenticação
- `MODELS.md` - Documentação dos modelos

## 🎉 Status do Projeto

**✅ PROJETO 100% FUNCIONAL!**

Todas as funcionalidades foram implementadas e testadas:
- ✅ Autenticação
- ✅ Painel Administrativo
- ✅ Portal do Aluno
- ✅ CRUD de Notificações
- ✅ Gerenciamento de Grupos
- ✅ Upload de Anexos
- ✅ Sistema de Leitura
- ✅ Interface Responsiva

## 🚀 Próximas Melhorias Sugeridas

1. **Notificações em Tempo Real**
   - WebSockets com Django Channels
   - Notificações push no navegador

2. **Envio por Email/SMS**
   - Integração com serviços de email
   - Envio de SMS para notificações urgentes

3. **Busca e Filtros**
   - Busca por título/conteúdo
   - Filtros por grupo, prioridade, data

4. **Estatísticas Avançadas**
   - Gráficos de leituras
   - Relatórios de engajamento

5. **API REST**
   - Django REST Framework
   - App mobile

---

**Desenvolvido para o IFBA - Instituto Federal da Bahia** 🎓

