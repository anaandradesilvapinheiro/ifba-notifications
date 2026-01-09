# Modelos de Dados - IFBA Notificações

## 📋 Visão Geral

O sistema possui 5 modelos principais que gerenciam grupos, notificações, anexos, inscrições e leituras.

## 🗂️ Estrutura dos Modelos

### 1. Grupo

Representa grupos de notificação aos quais os usuários podem se inscrever.

**Campos:**
- `nome` (CharField) - Nome único do grupo
- `descricao` (TextField) - Descrição do grupo
- `cor` (CharField) - Cor em hexadecimal para identificação visual
- `icone` (CharField) - Classe do ícone Font Awesome
- `ativo` (BooleanField) - Se o grupo está ativo
- `criado_em` (DateTimeField) - Data de criação
- `atualizado_em` (DateTimeField) - Data da última atualização

**Métodos:**
- `total_inscritos()` - Retorna quantidade de usuários inscritos
- `total_notificacoes()` - Retorna quantidade de notificações enviadas

**Exemplos de Grupos:**
- Avisos Gerais
- Informática - 3º Ano
- Eventos
- Biblioteca
- Secretaria
- Coordenação

---

### 2. Notificacao

Representa notificações enviadas pelos professores/administradores.

**Campos:**
- `titulo` (CharField) - Título da notificação
- `conteudo` (TextField) - Conteúdo completo
- `autor` (ForeignKey → User) - Quem criou a notificação
- `grupos` (ManyToManyField → Grupo) - Grupos destinatários
- `prioridade` (CharField) - BAIXA, NORMAL, ALTA, URGENTE
- `publicada` (BooleanField) - Se está publicada ou é rascunho
- `data_publicacao` (DateTimeField) - Quando foi/será publicada
- `criada_em` (DateTimeField) - Data de criação
- `atualizada_em` (DateTimeField) - Data da última atualização

**Métodos:**
- `total_destinatarios()` - Retorna quantidade de usuários que receberão
- `get_prioridade_badge_class()` - Retorna classe CSS do badge de prioridade

**Relacionamentos:**
- Uma notificação pode ter **múltiplos grupos** (ManyToMany)
- Uma notificação pertence a **um autor** (ForeignKey)
- Uma notificação pode ter **múltiplos anexos** (reverse ForeignKey)

---

### 3. Anexo

Representa arquivos anexados às notificações.

**Campos:**
- `notificacao` (ForeignKey → Notificacao) - Notificação relacionada
- `arquivo` (FileField) - Arquivo enviado
- `nome_original` (CharField) - Nome original do arquivo
- `tamanho` (PositiveIntegerField) - Tamanho em bytes
- `tipo_arquivo` (CharField) - MIME type do arquivo
- `enviado_em` (DateTimeField) - Data de upload

**Métodos:**
- `get_tamanho_formatado()` - Retorna tamanho formatado (KB, MB, GB)
- `get_icone()` - Retorna ícone apropriado baseado no tipo

**Upload:**
- Arquivos salvos em: `media/notificacoes/anexos/YYYY/MM/DD/`

**Tipos de Arquivo Suportados:**
- Imagens (PNG, JPG, GIF)
- Documentos (PDF, DOC, DOCX)
- Planilhas (XLS, XLSX)
- Apresentações (PPT, PPTX)
- Vídeos e áudios
- Arquivos compactados (ZIP, RAR)

---

### 4. Inscricao

Relacionamento many-to-many entre User e Grupo.

**Campos:**
- `usuario` (ForeignKey → User) - Usuário inscrito
- `grupo` (ForeignKey → Grupo) - Grupo da inscrição
- `ativo` (BooleanField) - Se a inscrição está ativa
- `inscrito_em` (DateTimeField) - Data da inscrição
- `atualizado_em` (DateTimeField) - Data da última atualização

**Constraints:**
- `unique_together` = ['usuario', 'grupo'] - Um usuário não pode se inscrever duas vezes no mesmo grupo

**Funcionalidade:**
- Permite que usuários se inscrevam/desinscrevam de grupos
- Controla quais notificações cada usuário receberá
- Pode ser ativada/desativada sem deletar o registro

---

### 5. LeituraNotificacao

Rastreia quais notificações foram lidas por quais usuários.

**Campos:**
- `usuario` (ForeignKey → User) - Usuário que leu
- `notificacao` (ForeignKey → Notificacao) - Notificação lida
- `lida_em` (DateTimeField) - Quando foi lida

**Constraints:**
- `unique_together` = ['usuario', 'notificacao'] - Evita duplicatas

**Funcionalidade:**
- Marca notificações como lidas
- Permite mostrar badge de "não lidas"
- Útil para estatísticas de engajamento

---

## 🔗 Diagrama de Relacionamentos

```
User (accounts.User)
  |
  ├─── 1:N ──> Notificacao (autor)
  |
  └─── N:M ──> Grupo (através de Inscricao)
       |
       └─── N:M ──> Notificacao (grupos destinatários)
            |
            ├─── 1:N ──> Anexo
            |
            └─── N:M ──> User (através de LeituraNotificacao)
```

## 📊 Fluxo de Dados

### Envio de Notificação:
1. Professor cria uma **Notificacao**
2. Seleciona um ou mais **Grupos** destinatários
3. Opcionalmente adiciona **Anexos**
4. Publica a notificação

### Recebimento:
1. Sistema identifica todos os usuários com **Inscricao** ativa nos grupos
2. Notificação aparece para esses usuários
3. Quando o usuário lê, cria-se um registro em **LeituraNotificacao**

## 🎨 Prioridades de Notificação

| Prioridade | Badge Class | Uso |
|------------|-------------|-----|
| BAIXA | `bg-secondary` | Informações não urgentes |
| NORMAL | `bg-info` | Avisos comuns |
| ALTA | `bg-warning` | Avisos importantes |
| URGENTE | `bg-danger` | Avisos críticos/urgentes |

## 📁 Estrutura de Arquivos

```
notifications/
├── models.py           # Definição dos modelos
├── admin.py            # Configuração do Django Admin
├── migrations/
│   └── 0001_initial.py # Migração inicial
└── ...

media/                  # Arquivos de upload
└── notificacoes/
    └── anexos/
        └── 2024/
            └── 11/
                └── 12/
                    └── arquivo.pdf
```

## 🔧 Django Admin

Todos os modelos estão registrados no Django Admin com:

### GrupoAdmin
- Lista: nome, descrição, cor, ícone, ativo, total inscritos
- Filtros: ativo, data de criação
- Busca: nome, descrição

### NotificacaoAdmin
- Lista: título, autor, prioridade, publicada, data
- Filtros: prioridade, publicada, data, grupos
- Busca: título, conteúdo, autor
- Inline: Anexos
- Hierarquia: Por data de publicação

### AnexoAdmin
- Lista: nome, notificação, tamanho, tipo, data
- Filtros: tipo, data
- Busca: nome, título da notificação

### InscricaoAdmin
- Lista: usuário, grupo, ativo, data
- Filtros: ativo, grupo, data
- Busca: usuário, grupo
- Hierarquia: Por data de inscrição

### LeituraNotificacaoAdmin
- Lista: usuário, notificação, data
- Filtros: data
- Busca: usuário, notificação
- Hierarquia: Por data de leitura

## 💾 Dados de Exemplo

Execute o script para popular o banco:

```bash
uv run python create_sample_data.py
```

**Cria:**
- 6 grupos (Avisos Gerais, Informática, Eventos, etc.)
- 6 notificações de exemplo
- 4 inscrições para o usuário "aluno"

## 🔍 Queries Úteis

### Buscar notificações de um usuário:
```python
from notifications.models import Notificacao, Inscricao

# Grupos do usuário
grupos_usuario = Inscricao.objects.filter(
    usuario=user, 
    ativo=True
).values_list('grupo_id', flat=True)

# Notificações desses grupos
notificacoes = Notificacao.objects.filter(
    grupos__id__in=grupos_usuario,
    publicada=True
).distinct().order_by('-data_publicacao')
```

### Notificações não lidas:
```python
from notifications.models import LeituraNotificacao

# IDs das notificações já lidas
lidas_ids = LeituraNotificacao.objects.filter(
    usuario=user
).values_list('notificacao_id', flat=True)

# Notificações não lidas
nao_lidas = notificacoes.exclude(id__in=lidas_ids)
```

### Marcar como lida:
```python
from notifications.models import LeituraNotificacao

LeituraNotificacao.objects.get_or_create(
    usuario=user,
    notificacao=notificacao
)
```

## 🚀 Próximos Passos

- [ ] Implementar views para listar notificações
- [ ] Criar interface para gerenciar inscrições
- [ ] Adicionar sistema de busca e filtros
- [ ] Implementar notificações em tempo real (WebSockets)
- [ ] Adicionar envio por email/SMS
- [ ] Criar dashboard com estatísticas

