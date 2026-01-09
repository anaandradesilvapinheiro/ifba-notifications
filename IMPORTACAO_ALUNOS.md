# 📥 Sistema de Importação de Alunos - IFBA

Sistema para importação em lote de alunos via arquivo CSV.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Como Usar](#como-usar)
- [Formato do CSV](#formato-do-csv)
- [Regras de Importação](#regras-de-importação)
- [Interface Web](#interface-web)
- [Testes](#testes)

---

## 🎯 Visão Geral

O sistema de importação de alunos permite que administradores e professores cadastrem múltiplos alunos de uma só vez através de um arquivo CSV.

### ✨ Características

- ✅ **Importação em Lote** - Cadastre dezenas ou centenas de alunos de uma vez
- ✅ **Validação Automática** - Valida dados antes de importar
- ✅ **Atualização Inteligente** - Atualiza alunos existentes ao invés de duplicar
- ✅ **Senha Automática** - Define a matrícula como senha inicial
- ✅ **Username Único** - Gera username automaticamente baseado no email
- ✅ **Feedback Detalhado** - Mostra quantos foram criados, atualizados e erros
- ✅ **CSV de Exemplo** - Download de arquivo modelo
- ✅ **Estatísticas** - Visualize total de alunos cadastrados

---

## 🚀 Como Usar

### Via Interface Web

1. **Acesse o Painel Administrativo**
   - Faça login como admin ou professor
   - Acesse: `/painel/`

2. **Clique em "Importar Alunos"**
   - No dashboard, clique no card verde "Importar Alunos"
   - Ou acesse diretamente: `/painel/importar-alunos/`

3. **Baixe o CSV de Exemplo (Opcional)**
   - Clique em "Baixar CSV de Exemplo"
   - Use como modelo para seu arquivo

4. **Prepare seu Arquivo CSV**
   - Crie um arquivo CSV com as colunas: `nome`, `email`, `matricula`
   - Preencha com os dados dos alunos

5. **Faça o Upload**
   - Selecione o arquivo CSV
   - Clique em "Importar Alunos"
   - Aguarde o processamento

6. **Verifique o Resultado**
   - O sistema mostrará quantos alunos foram criados/atualizados
   - Se houver erros, eles serão listados

---

## 📄 Formato do CSV

### Estrutura Básica

O arquivo CSV deve ter **exatamente** estas 3 colunas:

| Coluna     | Descrição                    | Obrigatório | Exemplo                  |
|------------|------------------------------|-------------|--------------------------|
| `nome`     | Nome completo do aluno       | ✅ Sim      | João Silva               |
| `email`    | Email institucional          | ✅ Sim      | joao@ifba.edu.br         |
| `matricula`| Número de matrícula          | ✅ Sim      | 20241001                 |

### Exemplo de Arquivo CSV

```csv
nome,email,matricula
Ana Paula Silva,ana.paula@ifba.edu.br,20241001
Bruno Costa Santos,bruno.costa@ifba.edu.br,20241002
Carla Mendes Oliveira,carla.mendes@ifba.edu.br,20241003
Daniel Ferreira Lima,daniel.ferreira@ifba.edu.br,20241004
Eduarda Souza Rocha,eduarda.souza@ifba.edu.br,20241005
```

### Regras de Formatação

1. **Primeira linha** = Cabeçalhos (nome, email, matricula)
2. **Demais linhas** = Dados dos alunos
3. **Separador** = Vírgula (,)
4. **Encoding** = UTF-8 (recomendado)
5. **Extensão** = .csv

### Como Criar o CSV

#### No Excel / Google Sheets:
1. Crie uma planilha com as 3 colunas
2. Preencha os dados
3. Salve como "CSV (separado por vírgulas)"

#### No Editor de Texto:
1. Crie um arquivo .txt
2. Digite os dados no formato acima
3. Salve com extensão .csv

---

## 📐 Regras de Importação

### 1. Criação de Usuários

Quando um aluno **não existe** no sistema:

- ✅ Cria novo usuário
- ✅ Define `user_type = STUDENT`
- ✅ Define username = número da matrícula
- ✅ Define senha = número da matrícula

**Exemplo:**
```
Email: ana.paula@ifba.edu.br
Matrícula: 20241001
Username: 20241001
Senha: 20241001
```

### 2. Atualização de Usuários

Quando um aluno **já existe** (mesmo email OU mesma matrícula):

- ✅ Atualiza nome
- ✅ Atualiza email
- ✅ Atualiza matrícula
- ✅ Define `user_type = STUDENT`
- ❌ **NÃO** altera a senha

### 3. Validações

O sistema valida:

- ✅ Arquivo é .csv
- ✅ Cabeçalhos estão corretos
- ✅ Todas as colunas obrigatórias estão preenchidas
- ✅ Email é válido
- ✅ Matrícula não está vazia

### 4. Tratamento de Erros

Se houver erro em uma linha:

- ⚠️ A linha é pulada
- ✅ As outras linhas continuam sendo processadas
- 📝 O erro é registrado e exibido ao final

---

## 🖥️ Interface Web

### Página de Importação

A página `/painel/importar-alunos/` contém:

#### 1. **Formulário de Upload**
- Campo para selecionar arquivo CSV
- Botão "Importar Alunos"
- Instruções de uso

#### 2. **Instruções Detalhadas**
- Como preparar o arquivo
- Formato esperado
- Exemplo de CSV

#### 3. **Download de Exemplo**
- Botão para baixar CSV modelo
- Arquivo com 5 alunos de exemplo

#### 4. **Estatísticas**
- Total de alunos cadastrados
- Alunos ativos
- Alunos cadastrados hoje

### Mensagens de Feedback

Após a importação, o sistema exibe:

- ✅ **Sucesso**: "X aluno(s) criado(s) com sucesso!"
- ℹ️ **Info**: "X aluno(s) atualizado(s)"
- ⚠️ **Aviso**: "X erro(s) encontrado(s): [lista de erros]"

---

## 🧪 Testes

### Teste Automatizado

Execute o script de teste:

```bash
uv run python test_import_csv.py
```

Este script:
1. Lê o arquivo `test_import_alunos.csv`
2. Importa 10 alunos de teste
3. Valida os dados importados
4. Testa login com um dos alunos
5. Exibe relatório completo

**Resultado esperado:**
```
✅ Criados: 10
🔄 Atualizados: 0
❌ Erros: 0
✅ Login bem-sucedido!
```

### Teste Manual

1. Acesse `/painel/importar-alunos/`
2. Baixe o CSV de exemplo
3. Faça upload do arquivo
4. Verifique as mensagens de sucesso
5. Acesse `/admin/accounts/user/` para ver os alunos criados

### Teste de Login

Após importar, teste o login de um aluno:

1. Faça logout
2. Acesse `/accounts/login/`
3. Use:
   - **Username**: número da matrícula (ex: 20241001)
   - **Senha**: número da matrícula (ex: 20241001)
4. Deve redirecionar para `/portal/` (Portal do Aluno)

---

## 🔐 Segurança

### Senhas Iniciais

- ⚠️ **Senha inicial = Matrícula**
- 📢 **Oriente os alunos** a alterarem a senha no primeiro acesso
- 🔒 Senhas são armazenadas com hash (seguro)

### Permissões

- ✅ Apenas **admins** e **professores** podem importar
- ❌ Alunos **não** têm acesso à importação
- 🔒 Proteção com `@login_required` e verificação de `user_is_admin()`

---

## 📊 Estatísticas

A página de importação exibe:

### Total de Alunos
Todos os usuários com `user_type = STUDENT`

### Alunos Ativos
Usuários com `is_active = True`

### Cadastrados Hoje
Alunos criados na data atual

---

## 🛠️ Implementação Técnica

### View: `importar_alunos()`

**Localização:** `admin_panel/views.py`

**Funcionalidades:**
- Upload de arquivo CSV
- Validação de formato e cabeçalhos
- Processamento em transação atômica
- Criação/atualização de usuários
- Geração de username único
- Feedback detalhado

### View: `download_csv_exemplo()`

**Localização:** `admin_panel/views.py`

**Funcionalidades:**
- Gera CSV de exemplo dinamicamente
- Retorna arquivo para download
- Inclui BOM UTF-8 para compatibilidade com Excel

### Template: `importar_alunos.html`

**Localização:** `admin_panel/templates/admin_panel/importar_alunos.html`

**Componentes:**
- Formulário de upload
- Instruções de uso
- Exemplo de formato
- Botão de download
- Estatísticas

---

## 📝 Exemplos de Uso

### Exemplo 1: Importar Turma Nova

```csv
nome,email,matricula
Aluno Um,aluno1@ifba.edu.br,20241001
Aluno Dois,aluno2@ifba.edu.br,20241002
Aluno Três,aluno3@ifba.edu.br,20241003
```

**Resultado:**
- 3 alunos criados
- Usernames: 20241001, 20241002, 20241003
- Senhas: 20241001, 20241002, 20241003

### Exemplo 2: Atualizar Dados

Se `aluno1@ifba.edu.br` já existe:

```csv
nome,email,matricula
Aluno Um Silva,aluno1@ifba.edu.br,20241001
```

**Resultado:**
- 0 alunos criados
- 1 aluno atualizado (nome alterado para "Aluno Um Silva")
- Senha **não** é alterada

### Exemplo 3: Importação com Erros

```csv
nome,email,matricula
João Silva,joao@ifba.edu.br,20241001
,maria@ifba.edu.br,20241002
Pedro Santos,,20241003
```

**Resultado:**
- 1 aluno criado (João Silva)
- 2 erros:
  - Linha 3: Dados incompletos (nome vazio)
  - Linha 4: Dados incompletos (matrícula vazia)

---

## 🎓 Boas Práticas

1. **Sempre baixe o CSV de exemplo** antes de criar o seu
2. **Valide os dados** antes de importar (emails corretos, matrículas únicas)
3. **Faça backup** antes de importações grandes
4. **Teste com poucos alunos** primeiro
5. **Oriente os alunos** sobre a senha inicial
6. **Verifique os erros** após a importação

---

## 🔄 Fluxo de Importação

```
1. Admin acessa /painel/importar-alunos/
         ↓
2. Faz upload do arquivo CSV
         ↓
3. Sistema valida formato e cabeçalhos
         ↓
4. Para cada linha do CSV:
   - Valida dados
   - Verifica se aluno existe (email ou matrícula)
   - Se existe: atualiza
   - Se não existe: cria novo
         ↓
5. Exibe resultado:
   - X criados
   - Y atualizados
   - Z erros
```

---

## 📞 Suporte

Em caso de problemas:

1. Verifique se o arquivo está no formato correto
2. Verifique se os cabeçalhos estão exatos: `nome,email,matricula`
3. Verifique se não há linhas vazias
4. Verifique o encoding do arquivo (UTF-8)
5. Consulte os logs de erro exibidos na interface

---

**Desenvolvido para o IFBA - Instituto Federal da Bahia** 🎓

