"""
Fase 2/5 - OCR das questões do ENEM (Gemini) em paralelo.
Variação 04: usa ThreadPoolExecutor para processar várias imagens ao mesmo tempo.

Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!

Uso:  python extrair.py [pasta_imagens] [pasta_saida]
      THREADS=3 python extrair.py        (padrão: 3 threads; no plano gratuito use poucas)
"""

import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_random_exponential

MODELO = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
THREADS = int(os.getenv("THREADS", "3"))
PROMPT = (
    "Faça a transcrição fiel desta questão do ENEM (texto, enunciado e alternativas A-E). "
    "Descreva cada figura, gráfico ou tabela no lugar em que aparece usando "
    "[FIGURA: descrição]. Não acrescente nada além da questão."
)

trava_print = threading.Lock()


def log(msg):
    with trava_print:
        print(msg, flush=True)


@retry(stop=stop_after_attempt(5), wait=wait_random_exponential(min=3, max=60), reraise=True)
def transcrever(cliente, caminho):
    with open(caminho, "rb") as f:
        parte = types.Part.from_bytes(data=f.read(), mime_type="image/png")
    return cliente.models.generate_content(model=MODELO, contents=[PROMPT, parte]).text


def tarefa(cliente, entrada, saida, nome):
    destino = os.path.join(saida, nome.replace(".png", ".txt"))
    texto = transcrever(cliente, os.path.join(entrada, nome))
    with open(destino, "w", encoding="utf-8") as f:
        f.write(texto)
    return nome


def main():
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY não definida.")
    aqui = os.path.dirname(os.path.abspath(__file__))
    entrada = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "..", "questoes_enem")
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(aqui, "textos_extraidos")
    os.makedirs(saida, exist_ok=True)

    nomes = [
        n for n in sorted(os.listdir(entrada))
        if n.endswith(".png") and not os.path.exists(os.path.join(saida, n.replace(".png", ".txt")))
    ]
    log(f"{len(nomes)} imagens pendentes, {THREADS} threads")

    cliente = genai.Client()
    falhas = 0
    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        futuros = {pool.submit(tarefa, cliente, entrada, saida, n): n for n in nomes}
        for futuro in as_completed(futuros):
            nome = futuros[futuro]
            try:
                futuro.result()
                log(f"OK    {nome}")
            except Exception as erro:
                falhas += 1
                log(f"FALHA {nome}: {erro}")

    log(f"Terminado: {len(nomes) - falhas} ok, {falhas} falhas")


if __name__ == "__main__":
    main()
