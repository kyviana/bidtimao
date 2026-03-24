# 🏟️ BID Monitor - Corinthians → Telegram

Monitora o BID da CBF a cada 15 minutos e envia notificações
no Telegram quando houver novas publicações do Corinthians.

---

## 📋 Pré-requisitos

### 1. Criar o Bot no Telegram

1. Abre o Telegram e busca por **@BotFather**
2. Manda `/newbot`
3. Escolhe um nome (ex: `Corinthians BID Monitor`)
4. Escolhe um username (ex: `corinthians_bid_bot`)
5. Copia o **TOKEN** que ele te enviar

### 2. Descobrir seu Chat ID

1. Manda qualquer mensagem pro seu bot recém-criado
2. Acessa no navegador:
   ```
   https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
   ```
3. Procura por `"chat":{"id":` no JSON — esse número é seu **Chat ID**

---

## 🚀 Deploy no Railway

### Passo 1 — Criar conta
Acessa **railway.app** e cria uma conta gratuita (pode usar GitHub).

### Passo 2 — Novo projeto
1. Clica em **"New Project"**
2. Escolhe **"Deploy from GitHub repo"**
   - Ou **"Empty project"** se for subir os arquivos manualmente

### Passo 3 — Subir os arquivos
Se usar GitHub:
1. Cria um repositório privado
2. Coloca os 3 arquivos dentro:
   - `bid_corinthians_telegram.py`
   - `requirements.txt`
   - `Dockerfile`
3. Conecta o repositório no Railway

Se não usar GitHub:
1. Instala o Railway CLI: `npm install -g @railway/cli`
2. Na pasta do projeto: `railway login` → `railway up`

### Passo 4 — Configurar variáveis de ambiente
No painel do Railway, vai em **Variables** e adiciona:

| Variável | Valor |
|----------|-------|
| `TELEGRAM_TOKEN` | Token do @BotFather |
| `TELEGRAM_CHAT_ID` | Seu Chat ID |

### Passo 5 — Volume persistente (opcional mas recomendado)
Para o histórico sobreviver a reinicializações:
1. No Railway, clica em **"Add Volume"**
2. Mount path: `/data`

### Passo 6 — Deploy!
O Railway detecta o Dockerfile automaticamente e faz o deploy.
Acompanha os logs em tempo real na aba **"Deployments"**.

---

## 📨 Exemplo de notificação

```
🟢 Nova publicação no BID
━━━━━━━━━━━━━━━━━━━━
⚽ Clube: Corinthians-SP
👤 Atleta: Arthur Guedes Oliveira
🏷️ Apelido: ARTHUR GUEDES
📋 Tipo: Liberar
🔢 Contrato: 2784251SP
🪪 Inscrição CBF: 943661
🎂 Nascimento: 04/06/2014
🕐 Publicado em: 24/03/2026
```

---

## ⚙️ Configurações

| Parâmetro | Valor padrão | Onde alterar |
|-----------|-------------|--------------|
| Intervalo | 15 minutos | `INTERVALO_MINUTOS` no script |
| Clube | Corinthians (20001) | `CODIGO_CLUBE` no script |
| Estado | SP | `UF` no script |

---

## ❓ Problemas comuns

**Bot não manda mensagem:**
- Confirme que mandou uma mensagem pro bot antes de buscar o Chat ID
- Verifique se o TOKEN está correto

**Captcha sempre errado:**
- O OCR pode ter dificuldades com alguns estilos de captcha
- Solução futura: integrar serviço 2captcha (~$3/mês)

**Railway pausando o serviço:**
- No plano gratuito o Railway pode pausar após inatividade
- Solução: assinar o plano Hobby ($5/mês) para rodar 24/7

---

## 💰 Custo estimado

| Serviço | Custo |
|---------|-------|
| Railway Hobby | ~$5/mês |
| Telegram Bot | Gratuito |
| **Total** | **~$5/mês** |
