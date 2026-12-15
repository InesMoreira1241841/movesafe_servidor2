"""Simulador de integração (dados sintéticos; não representam fisiologia real).
Uso: python simulador.py [URL] [CHAVE] [SESSAO_ID] [normal|fadiga|sobrecarga|falha]
"""
import sys
import time
import math
from datetime import datetime, timezone
import requests

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")
CHAVE = sys.argv[2] if len(sys.argv) > 2 else ""
SESSAO_ID = int(sys.argv[3]) if len(sys.argv) > 3 else 1
CENARIO = sys.argv[4] if len(sys.argv) > 4 else "normal"
if CENARIO not in {"normal", "fadiga", "sobrecarga", "falha"}:
    raise SystemExit("Cenário inválido.")

headers = {"X-API-Key": CHAVE, "Content-Type": "application/json"}
indice = 0
print(f"A enviar cenário {CENARIO!r} para sessão {SESSAO_ID} em {URL}")
try:
    while True:
        t = indice / 60.0
        progressao = min(indice / 180.0, 1.0)
        if CENARIO == "fadiga":
            fc = 85 + 35 * progressao + 3 * math.sin(t)
            rmssd = max(12, 48 - 25 * progressao + 2 * math.sin(t / 2))
            emg = 0.25 + 0.35 * progressao + 0.02 * math.sin(t)
            fadiga = min(95, 10 + 70 * progressao)
            zona = "segura" if progressao < .35 else ("limite" if progressao < .8 else "sobrecarga")
        elif CENARIO == "sobrecarga":
            fc, rmssd, emg, fadiga, zona = 155, 11, 0.85, 92, "sobrecarga"
        else:
            fc = 90 + 5 * math.sin(t)
            rmssd = 42 + 3 * math.sin(t / 2)
            emg = 0.32 + 0.03 * math.sin(t)
            fadiga = 15 + 3 * abs(math.sin(t / 3))
            zona = "segura"

        if CENARIO == "falha" and indice % 30 == 0 and indice > 0:
            print("Pausa simulada de comunicação (10 s)")
            time.sleep(10)

        dados = {
            "sessao_id": SESSAO_ID,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "temperatura": round(36.7 + 0.2 * progressao, 2),
            "fc": int(round(fc)), "rmssd": round(rmssd, 2),
            "emg_rms": round(emg, 4), "fadiga_pct": round(fadiga, 1),
            "zona": zona, "alerta_ativo": zona == "sobrecarga"
        }
        try:
            resposta = requests.post(URL + "/api/dados", json=dados, headers=headers, timeout=(3, 5))
            print(resposta.status_code, zona, resposta.text[:160])
            if resposta.status_code == 409:
                print("Sessão terminada no Servidor 2. Simulador encerrado.")
                break
            if resposta.status_code in (400, 401, 404):
                print("Erro não recuperável; verificar payload, chave ou sessão.")
                break
        except requests.RequestException as exc:
            print("Falha temporária de comunicação:", exc)
        indice += 1
        time.sleep(1)
except KeyboardInterrupt:
    print("Simulador interrompido pelo utilizador.")
