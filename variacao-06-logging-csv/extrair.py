"""
Fase 2/5 - OCR das questões do ENEM com Gemini.
Variação 06: registra tudo com o módulo logging (tela + extracao.log) e gera
um relatório relatorio.csv com status, tempo e tamanho do texto de cada imagem.

Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!

Uso:  python extrair.py [pasta_imagens] [pasta_saida]
"""

import csv
import logging
import os
import sys
import time

from google import genai
from google.genai import types
from tenacity import before_sleep_log, retry, stop_after_attempt, wait_exponential

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
PROMPT = """Extraia o conteúdo desta questão do ENEM.
Regras:
- Transcrição literal do texto-base, do comando e das alternativas (A a E).
- Figuras, gráficos e tabelas: descreva em [FIGURA: ...] exatamente onde aparecem.
- Responda só com a questão transcrita."""

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-7s %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler(os.path.join(AQUI, "extracao.log"), encoding="utf-8")],
)
log = logging.getLogger("ocr-enem")


@retry(stop=stop_after_attempt(4), wait=wait_exponential(min=4, max=60), reraise=True,
       before_sleep=before_sleep_log(log, logging.WARNING))
def chamar_gemini(cliente, dados):
    parte = types.Part.from_bytes(data=dados, mime_type="image/png")
    return cliente.models.generate_content(model=MODELO, contents=[PROMPT, parte]).text


def main():
    if not os.getenv("GEMINI_API_KEY"):
        log.error("Variável GEMINI_API_KEY não definida.")
        sys.exit(1)
    entrada = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "questoes_enem")
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, "textos_extraidos")
    os.makedirs(saida, exist_ok=True)

    cliente = genai.Client()
    linhas = []
    for nome in sorted(os.listdir(entrada)):
        if not nome.endswith(".png"):
            continue
        destino = os.path.join(saida, nome[:-4] + ".txt")
        if os.path.exists(destino):
            log.info("pulando %s (já extraída)", nome)
            linhas.append({"imagem": nome, "status": "existente", "segundos": 0, "caracteres": os.path.getsize(destino)})
            continue
        inicio = time.perf_counter()
        try:
            with open(os.path.join(entrada, nome), "rb") as f:
                texto = chamar_gemini(cliente, f.read())
            with open(destino, "w", encoding="utf-8") as f:
                f.write(texto)
            status, tamanho = "ok", len(texto)
            log.info("extraída %s (%d caracteres)", nome, tamanho)
        except Exception as erro:
            status, tamanho = f"erro: {erro}", 0
            log.exception("falha em %s", nome)
        linhas.append({"imagem": nome, "status": status,
                       "segundos": round(time.perf_counter() - inicio, 1), "caracteres": tamanho})

    relatorio = os.path.join(AQUI, "relatorio.csv")
    with open(relatorio, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=["imagem", "status", "segundos", "caracteres"])
        escritor.writeheader()
        escritor.writerows(linhas)
    log.info("relatório salvo em %s", relatorio)


if __name__ == "__main__":
    main()
