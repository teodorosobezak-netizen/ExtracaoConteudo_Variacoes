# -*- coding: utf-8 -*-
# Fase 2/5 - Extração de conteúdo das questões do ENEM
# Variação 07: o prompt fica num arquivo separado (prompt.txt), fácil de ajustar sem
# mexer no código, e cada saída ganha um cabeçalho com metadados da extração.
#
# Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!
#
# Uso:  python extrair.py [pasta_imagens] [pasta_saida]

import datetime
import glob
import os
import sys

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_fixed

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


def ler_prompt():
    with open(os.path.join(AQUI, "prompt.txt"), encoding="utf-8") as f:
        return f.read().strip()


@retry(stop=stop_after_attempt(4), wait=wait_fixed(10), reraise=True)
def extrair(cliente, prompt, caminho):
    with open(caminho, "rb") as f:
        imagem = types.Part.from_bytes(data=f.read(), mime_type="image/png")
    return cliente.models.generate_content(model=MODELO, contents=[prompt, imagem]).text.strip()


def cabecalho(nome_imagem):
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"# imagem: {nome_imagem} | modelo: {MODELO} | extraído em: {agora}\n\n"


def main():
    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit("Falta a variável de ambiente GEMINI_API_KEY.")
    entrada = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "questoes_enem")
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, "textos_extraidos")
    os.makedirs(saida, exist_ok=True)

    prompt = ler_prompt()
    cliente = genai.Client()
    caminhos = sorted(glob.glob(os.path.join(entrada, "*.png")))

    feitas = 0
    for caminho in caminhos:
        nome = os.path.basename(caminho)
        destino = os.path.join(saida, nome.replace(".png", ".txt"))
        if os.path.isfile(destino):
            continue
        print(f"extraindo {nome} ...", end=" ", flush=True)
        try:
            conteudo = extrair(cliente, prompt, caminho)
        except Exception as erro:
            print(f"erro ({erro})")
            continue
        with open(destino, "w", encoding="utf-8") as f:
            f.write(cabecalho(nome) + conteudo + "\n")
        feitas += 1
        print("ok")

    print(f"{feitas} novas extrações; total de imagens: {len(caminhos)}")


if __name__ == "__main__":
    main()
