# 🔐 Teste de Login - Alunos Importados

## ✅ Problema Resolvido!

**Problema anterior:**
- Username era gerado a partir do email (ex: ana.paula)
- Alunos tentavam fazer login com a matrícula
- Login falhava

**Solução implementada:**
- Username agora é a **matrícula** do aluno
- Login intuitivo: matrícula + matrícula (como senha)

---

## 📝 Credenciais de Teste

Após importar o CSV `test_import_alunos.csv`, use estas credenciais:

### Aluno 1: Ana Paula Silva
- **Username:** `20241001`
- **Senha:** `20241001`
- **Email:** ana.paula@ifba.edu.br

### Aluno 2: Bruno Costa Santos
- **Username:** `20241002`
- **Senha:** `20241002`
- **Email:** bruno.costa@ifba.edu.br

### Aluno 3: Carla Mendes Oliveira
- **Username:** `20241003`
- **Senha:** `20241003`
- **Email:** carla.mendes@ifba.edu.br

---

## 🧪 Como Testar

### 1. Inicie o servidor
```bash
uv run python manage.py runserver
```

### 2. Acesse a página de login
```
http://localhost:8000/accounts/login/
```

### 3. Faça login com um aluno
- **Username:** 20241001
- **Senha:** 20241001

### 4. Verifique o redirecionamento
- Deve redirecionar para: `/portal/` (Portal do Aluno)
- Deve exibir mensagem: "Bem-vindo(a), Ana Paula Silva!"

---

## ✅ Resultado Esperado

```
✅ Login bem-sucedido
✅ Redirecionamento para /portal/
✅ Mensagem de boas-vindas
✅ Acesso ao portal do aluno
```

---

## 🔧 Alterações Realizadas

### 1. `admin_panel/views.py`
- Alterado: `username = email.split('@')[0]` 
- Para: `username = matricula`
- Removido: lógica de username único com contador

### 2. `accounts/templates/accounts/login.html`
- Adicionado hint: "Usuário (Matrícula ou SIAPE)"
- Adicionado texto de ajuda: "Alunos: use sua matrícula"
- Adicionado texto de ajuda: "Senha inicial dos alunos: número da matrícula"

### 3. `test_import_csv.py`
- Atualizado para usar matrícula como username

### 4. `IMPORTACAO_ALUNOS.md`
- Atualizada documentação com novo formato de username

---

## 📊 Teste Automatizado

O teste automatizado confirma que o login funciona:

```bash
uv run python test_import_csv.py
```

**Resultado:**
```
🔐 Testando login do aluno: Ana Paula Silva
   Username: 20241001
   Senha (matrícula): 20241001
   ✅ Login bem-sucedido!
```

---

## 🎓 Orientações para Alunos

**Primeiro acesso:**
1. Acesse: http://localhost:8000/accounts/login/
2. Digite sua **matrícula** no campo "Usuário"
3. Digite sua **matrícula** no campo "Senha"
4. Clique em "Entrar"

**Exemplo:**
- Se sua matrícula é `20241001`
- Username: `20241001`
- Senha: `20241001`

**Importante:**
- ⚠️ Altere sua senha após o primeiro acesso
- 🔒 Use uma senha forte e única
- 📧 Não compartilhe suas credenciais

---

**Problema resolvido! Os alunos agora conseguem fazer login usando a matrícula.** ✅

