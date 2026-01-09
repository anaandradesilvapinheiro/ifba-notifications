# 📧 Sistema de Canais de Notificação - IFBA

Sistema modular para envio de notificações por diferentes canais (Email, SMS, WhatsApp, etc).

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Canal de Email](#canal-de-email)
- [Configuração](#configuração)
- [Uso](#uso)
- [Testes](#testes)
- [Próximos Canais](#próximos-canais)

---

## 🎯 Visão Geral

O sistema de canais de notificação permite enviar notificações do IFBA por diferentes meios de comunicação de forma modular e extensível.

### ✨ Características

- **Modular**: Fácil adicionar novos canais (WhatsApp, SMS, Push, etc)
- **Rastreável**: Registra todas as entregas e seus status
- **Configurável**: Preferências por usuário e por canal
- **Otimizado**: Envio em lote para melhor performance
- **Resiliente**: Tratamento de erros e retry automático

### 📦 Canais Disponíveis

- ✅ **Email** - Implementado e funcional
- 🔜 **SMS** - Planejado
- 🔜 **WhatsApp** - Planejado
- 🔜 **Push Notification** - Planejado

---

## 🏗️ Arquitetura

### Estrutura de Diretórios

```
notification_channels/
├── channels/
│   ├── __init__.py
│   ├── base.py              # Classe abstrata base
│   └── email_channel.py     # Implementação do canal de email
├── templates/
│   └── notification_channels/
│       └── emails/
│           └── notificacao.html  # Template HTML para emails
├── models.py                # Modelos de dados
├── admin.py                 # Configuração do admin
├── services.py              # Serviço principal
└── migrations/
```

### Modelos de Dados

#### 1. **NotificationChannelConfig**
Configuração global de cada canal.

```python
class NotificationChannelConfig(models.Model):
    canal = models.CharField(max_length=20, choices=CHANNEL_CHOICES, unique=True)
    ativo = models.BooleanField(default=True)
    configuracao = models.JSONField(default=dict)
```

**Exemplo de uso:**
```python
# Ativar/desativar canal globalmente
config = NotificationChannelConfig.objects.get(canal='EMAIL')
config.ativo = False
config.save()
```

#### 2. **NotificationDelivery**
Rastreamento de cada entrega de notificação.

```python
class NotificationDelivery(models.Model):
    notificacao = models.ForeignKey(Notificacao, on_delete=models.CASCADE)
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE)
    canal = models.CharField(max_length=20)
    status = models.CharField(max_length=20)  # PENDING, SENDING, SENT, FAILED, DELIVERED, READ
    destinatario_endereco = models.CharField(max_length=255)
    mensagem_id = models.CharField(max_length=255)
    tentativas = models.IntegerField(default=0)
    erro_mensagem = models.TextField(blank=True)
```

**Status possíveis:**
- `PENDING` - Aguardando envio
- `SENDING` - Enviando
- `SENT` - Enviado com sucesso
- `FAILED` - Falha no envio
- `DELIVERED` - Entregue ao destinatário
- `READ` - Lido pelo destinatário

#### 3. **UserChannelPreference**
Preferências de cada usuário para cada canal.

```python
class UserChannelPreference(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    canal = models.CharField(max_length=20)
    ativo = models.BooleanField(default=True)
    endereco = models.CharField(max_length=255, blank=True)  # Email/telefone alternativo
    prioridade_minima = models.CharField(max_length=20)  # BAIXA, NORMAL, ALTA, URGENTE
```

**Exemplo de uso:**
```python
# Usuário só quer receber emails de notificações ALTA ou URGENTE
pref = UserChannelPreference.objects.create(
    usuario=aluno,
    canal='EMAIL',
    ativo=True,
    prioridade_minima='ALTA'
)
```

---

## 📧 Canal de Email

### Características

- ✅ Templates HTML responsivos
- ✅ Versão texto plano (fallback)
- ✅ Suporte a anexos
- ✅ Envio em lote otimizado
- ✅ Rastreamento de entregas
- ✅ Prefixo de prioridade no assunto

### Template de Email

O template HTML é responsivo e segue as cores institucionais do IFBA:

- **Header**: Gradiente verde (#2d5f3f → #3a7a52)
- **Badges**: Prioridade e grupos com cores distintas
- **Footer**: Informações institucionais e link para gerenciar preferências

### Configuração SMTP

#### Desenvolvimento (Console)
```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

Emails são exibidos no console/terminal.

#### Produção (Gmail)
```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'seu-email@gmail.com'
EMAIL_HOST_PASSWORD = 'sua-senha-de-app'  # Senha de app, não a senha normal!
DEFAULT_FROM_EMAIL = 'IFBA Notificações <noreply@ifba.edu.br>'
```

**⚠️ Importante para Gmail:**
1. Ative a verificação em 2 etapas
2. Gere uma "Senha de app" em https://myaccount.google.com/apppasswords
3. Use a senha de app, não sua senha normal

#### Produção (Outros SMTP)
```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.seuservidor.com'
EMAIL_PORT = 587  # ou 465 para SSL
EMAIL_USE_TLS = True  # ou EMAIL_USE_SSL = True
EMAIL_HOST_USER = 'usuario@seuservidor.com'
EMAIL_HOST_PASSWORD = 'sua-senha'
DEFAULT_FROM_EMAIL = 'IFBA Notificações <noreply@ifba.edu.br>'
```

---

## 🚀 Uso

### 1. Via Interface Web (Recomendado)

Ao criar ou editar uma notificação no painel administrativo:

1. Preencha os dados da notificação
2. Marque "Publicar imediatamente"
3. Marque "📧 Enviar por Email"
4. Clique em "Criar Notificação"

O sistema automaticamente:
- Identifica todos os alunos inscritos nos grupos selecionados
- Filtra baseado nas preferências de cada usuário
- Envia os emails em lote
- Registra todas as entregas
- Exibe mensagens de sucesso/erro

### 2. Via Código Python

#### Envio Simples
```python
from notification_channels.services import notification_service

# Enviar notificação por email
resultado = notification_service.send_notification(
    notificacao=notificacao,
    canais=['EMAIL']
)

print(f"Enviados: {resultado['canais']['EMAIL']['sucesso']}")
print(f"Falhas: {resultado['canais']['EMAIL']['falhas']}")
```

#### Envio Direto com EmailChannel
```python
from notification_channels.channels.email_channel import EmailChannel

channel = EmailChannel()

# Enviar para um usuário
success = channel.send(notificacao, usuario)

# Enviar para múltiplos usuários (otimizado)
resultado = channel.send_bulk_optimized(notificacao, usuarios)
```

#### Obter Destinatários
```python
from notification_channels.services import notification_service

# Obter todos os destinatários de uma notificação
destinatarios = notification_service.get_notification_recipients(notificacao)
print(f"Total de destinatários: {len(destinatarios)}")
```

### 3. Via Django Admin

Acesse `/admin/notification_channels/` para:

- **NotificationChannelConfig**: Ativar/desativar canais globalmente
- **NotificationDelivery**: Ver histórico de entregas e status
- **UserChannelPreference**: Gerenciar preferências dos usuários

---

## 🧪 Testes

### Executar Testes Completos

```bash
uv run python test_email_channel.py
```

Este script executa 5 testes:

1. ✅ **Validação de Configuração** - Verifica se o canal está configurado
2. ✅ **Envio Individual** - Envia email para um usuário
3. ✅ **Envio em Lote** - Envia para múltiplos usuários
4. ✅ **Preferências** - Testa filtros de preferências
5. ✅ **Rastreamento** - Exibe histórico de entregas

### Teste Manual via Shell

```bash
uv run python manage.py shell
```

```python
from accounts.models import User
from notifications.models import Notificacao
from notification_channels.services import notification_service

# Obter notificação
notificacao = Notificacao.objects.filter(publicada=True).first()

# Enviar por email
resultado = notification_service.send_notification(
    notificacao=notificacao,
    canais=['EMAIL']
)

print(resultado)
```

---

## 🔮 Próximos Canais

### SMS (Planejado)

```python
# notification_channels/channels/sms_channel.py
class SMSChannel(NotificationChannel):
    CHANNEL_NAME = 'SMS'
    
    def send(self, notificacao, destinatario, **kwargs):
        # Integração com Twilio, AWS SNS, etc
        pass
```

### WhatsApp (Planejado)

```python
# notification_channels/channels/whatsapp_channel.py
class WhatsAppChannel(NotificationChannel):
    CHANNEL_NAME = 'WHATSAPP'
    
    def send(self, notificacao, destinatario, **kwargs):
        # Integração com WhatsApp Business API
        pass
```

### Push Notification (Planejado)

```python
# notification_channels/channels/push_channel.py
class PushChannel(NotificationChannel):
    CHANNEL_NAME = 'PUSH'
    
    def send(self, notificacao, destinatario, **kwargs):
        # Integração com Firebase Cloud Messaging
        pass
```

---

## 📊 Estatísticas e Monitoramento

### Ver Estatísticas de Envio

```python
from notification_channels.models import NotificationDelivery
from django.db.models import Count

# Estatísticas por status
stats = NotificationDelivery.objects.values('status').annotate(
    total=Count('id')
)

for stat in stats:
    print(f"{stat['status']}: {stat['total']}")
```

### Ver Taxa de Sucesso

```python
from notification_channels.models import NotificationDelivery

total = NotificationDelivery.objects.filter(canal='EMAIL').count()
sucesso = NotificationDelivery.objects.filter(
    canal='EMAIL',
    status='SENT'
).count()

taxa = (sucesso / total * 100) if total > 0 else 0
print(f"Taxa de sucesso: {taxa:.2f}%")
```

---

## 🛠️ Troubleshooting

### Emails não estão sendo enviados

1. Verifique se o canal está ativo:
```python
from notification_channels.models import NotificationChannelConfig
config = NotificationChannelConfig.objects.get(canal='EMAIL')
print(config.ativo)  # Deve ser True
```

2. Verifique as configurações SMTP em `settings.py`

3. Teste a conexão SMTP:
```bash
uv run python manage.py shell
```
```python
from django.core.mail import send_mail
send_mail('Teste', 'Mensagem de teste', 'from@example.com', ['to@example.com'])
```

### Usuário não recebe emails

1. Verifique se o usuário tem email cadastrado
2. Verifique as preferências do usuário:
```python
from notification_channels.models import UserChannelPreference
prefs = UserChannelPreference.objects.filter(usuario=usuario, canal='EMAIL')
for pref in prefs:
    print(f"Ativo: {pref.ativo}, Prioridade mínima: {pref.prioridade_minima}")
```

3. Verifique se o usuário está inscrito nos grupos da notificação

---

## 📝 Notas Finais

- O sistema usa `EMAIL_BACKEND = console` por padrão para desenvolvimento
- Para produção, configure SMTP adequadamente
- Todos os envios são rastreados no banco de dados
- Preferências de usuário são respeitadas automaticamente
- O sistema é extensível para novos canais

**Desenvolvido para o IFBA - Instituto Federal da Bahia** 🎓

