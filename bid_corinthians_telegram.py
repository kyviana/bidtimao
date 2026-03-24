"""
BID CBF Monitor - Corinthians → Telegram
==========================================
Monitora publicações do Corinthians no BID da CBF
e envia notificações automáticas via Telegram a cada 15 minutos.
"""

import requests
import base64
import json
import schedule
import time
import os
from datetime import datetime
from io import BytesIO
from PIL import Image
import pytesseract

# ============================================================
# ⚙️ CONFIGURAÇÕES — via variáveis de ambiente (Railway)
# ============================================================

TELEGRAM_TOKEN   = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

CODIGO_CLUBE = "20001"  # Corinthians-SP
UF           = "SP"

INTERVALO_MINUTOS = 15

# Histórico em arquivo (Railway mantém entre execuções se usar volume,
# mas como fallback usamos variável em memória também)
ARQUIVO_HISTORICO = "/data/bid_historico.json"
historico_memoria = set()

# ============================================================
# 📦 FUNÇÕES PRINCIPAIS
# ============================================================

def carregar_historico():
    """Carrega contratos já notificados."""
    global historico_memoria
    try:
        os.makedirs(os.path.dirname(ARQUIVO_HISTORICO), exist_ok=True)
        if os.path.exists(ARQUIVO_HISTORICO):
            with open(ARQUIVO_HISTORICO, "r") as f:
                historico_memoria = set(json.load(f))
    except Exception:
        pass  # Usa memória mesmo
    return historico_memoria


def salvar_historico(historico):
    """Salva contratos notificados."""
    global historico_memoria
    historico_memoria = historico
    try:
        os.makedirs(os.path.dirname(ARQUIVO_HISTORICO), exist_ok=True)
        with open(ARQUIVO_HISTORICO, "w") as f:
            json.dump(list(historico), f)
    except Exception:
        pass  # Segue com memória


def obter_captcha():
    """
    Busca o captcha do BID como imagem base64
    e retorna a sessão + texto do captcha via OCR.
    """
    sessao = requests.Session()
    sessao.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://bid.cbf.com.br/",
        "X-Requested-With": "XMLHttpRequest",
    })

    sessao.get("https://bid.cbf.com.br/")

    resp = sessao.get("https://bid.cbf.com.br/get-captcha-base64")
    if resp.status_code != 200:
        print(f"❌ Erro ao buscar captcha: {resp.status_code}")
        return None, None

    captcha_b64 = resp.text.strip().strip('"')
    imagem_bytes = base64.b64decode(captcha_b64)
    imagem = Image.open(BytesIO(imagem_bytes))

    texto = pytesseract.image_to_string(
        imagem,
        config="--psm 8 --oem 3 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    ).strip().lower()

    texto = ''.join(c for c in texto if c.isalnum())[:4]
    print(f"🔤 Captcha reconhecido: '{texto}'")
    return sessao, texto


def buscar_bid(data_str=None):
    """
    Consulta o BID da CBF para o Corinthians na data informada.
    Retorna lista de atletas publicados ou None em caso de erro.
    """
    if data_str is None:
        data_str = datetime.now().strftime("%d/%m/%Y")

    print(f"\n🔍 Consultando BID em {data_str}...")

    for tentativa in range(1, 4):
        print(f"   Tentativa {tentativa}/3...")
        sessao, captcha = obter_captcha()

        if not sessao or not captcha or len(captcha) < 3:
            print("   ⚠️ Captcha inválido, tentando novamente...")
            time.sleep(2)
            continue

        payload = {
            "data":         data_str,
            "uf":           UF,
            "codigo_clube": CODIGO_CLUBE,
            "captcha":      captcha,
        }

        resp = sessao.post(
            "https://bid.cbf.com.br/busca-json",
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"}
        )

        if resp.status_code == 200:
            try:
                atletas = resp.json()
                print(f"   ✅ {len(atletas)} publicação(ões) encontrada(s)")
                return atletas
            except Exception:
                print("   ⚠️ Resposta não é JSON válido (captcha errado?)")
        else:
            print(f"   ❌ Erro HTTP {resp.status_code}")

        time.sleep(3)

    print("❌ Não foi possível consultar o BID após 3 tentativas.")
    return None


def formatar_mensagem(atleta):
    """Formata a mensagem de notificação para o Telegram."""
    tipo      = atleta.get("tipocontrato", "N/A")
    nome      = atleta.get("nome", "N/A")
    apelido   = atleta.get("apelido", "")
    contrato  = atleta.get("contrato_numero", "N/A")
    inscricao = atleta.get("codigo_atleta", "N/A")
    nascimento = atleta.get("data_nascimento", "N/A")
    publicacao = atleta.get("data_publicacao", "N/A")
    inicio    = atleta.get("datainicio", "")
    termino   = atleta.get("datatermino", "")

    def fmt_data(d):
        if not d:
            return "—"
        try:
            return datetime.fromisoformat(d[:10]).strftime("%d/%m/%Y")
        except Exception:
            return d[:10] if d else "—"

    msg = (
        f"🟢 *Nova publicação no BID*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⚽ *Clube:* Corinthians-SP\n"
        f"👤 *Atleta:* {nome}\n"
        f"🏷️ *Apelido:* {apelido or '—'}\n"
        f"📋 *Tipo:* {tipo}\n"
        f"🔢 *Contrato:* {contrato}\n"
        f"🪪 *Inscrição CBF:* {inscricao}\n"
        f"🎂 *Nascimento:* {fmt_data(nascimento)}\n"
    )

    if inicio:
        msg += f"📅 *Início:* {fmt_data(inicio)}\n"
    if termino:
        msg += f"📅 *Término:* {fmt_data(termino)}\n"

    msg += f"🕐 *Publicado em:* {fmt_data(publicacao)}"
    return msg


def enviar_telegram(mensagem):
    """Envia mensagem via Telegram Bot API."""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id":    TELEGRAM_CHAT_ID,
        "text":       mensagem,
        "parse_mode": "Markdown",
    }
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            print("   📨 Mensagem enviada no Telegram!")
        else:
            print(f"   ❌ Erro Telegram: {resp.text}")
    except Exception as e:
        print(f"   ❌ Erro ao enviar Telegram: {e}")


def verificar_bid():
    """Função principal: verifica o BID e notifica novidades."""
    print(f"\n{'='*45}")
    print(f"⏰ {datetime.now().strftime('%d/%m/%Y %H:%M:%S')} — Verificando BID...")
    print(f"{'='*45}")

    historico = carregar_historico()
    atletas = buscar_bid()

    if atletas is None:
        return

    if len(atletas) == 0:
        print("   📭 Sem publicações hoje.")
        return

    novos = 0
    for atleta in atletas:
        id_contrato = str(atleta.get("id_contrato", ""))
        if id_contrato and id_contrato not in historico:
            mensagem = formatar_mensagem(atleta)
            enviar_telegram(mensagem)
            historico.add(id_contrato)
            novos += 1
            time.sleep(1)

    salvar_historico(historico)

    if novos == 0:
        print("   ✅ Sem novidades (já notificadas anteriormente).")
    else:
        print(f"   🎉 {novos} nova(s) publicação(ões) notificada(s)!")


# ============================================================
# 🚀 EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    print("=" * 45)
    print("🏟️  BID Monitor - Corinthians → Telegram")
    print(f"⏱️  Verificando a cada {INTERVALO_MINUTOS} minutos")
    print("=" * 45)

    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("\n⚠️  ATENÇÃO: Variáveis de ambiente não configuradas!")
        print("   Configure TELEGRAM_TOKEN e TELEGRAM_CHAT_ID no Railway.\n")

    # Roda imediatamente ao iniciar
    verificar_bid()

    # Agenda a cada 15 minutos
    schedule.every(INTERVALO_MINUTOS).minutes.do(verificar_bid)

    print(f"\n✅ Monitoramento ativo! Próxima verificação em {INTERVALO_MINUTOS} minutos.\n")

    while True:
        schedule.run_pending()
        time.sleep(30)
