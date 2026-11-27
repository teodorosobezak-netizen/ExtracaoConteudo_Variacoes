# Fase 2/5 - Extração de conteúdo das questões do ENEM
# Variação 05: todas as opções (modelo, pastas, prompt, tentativas) ficam em config.json.
#
# Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!
#
# Uso:  python extrair.py [pasta_imagens] [pasta_saida]
#       (os argumentos, se passados, sobrescrevem as pastas do config.json)

import json
import os
import sys
import time

from google import genai
from google.genai import types

AQUI = os.path.dirname(os.path.abspath(__file__))


def carregar_config():
    with open(os.path.join(AQUI, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    # caminhos relativos são relativos à pasta do script
    for chave in ("pasta_imagens", "pasta_saida"):
        if not os.path.isabs(cfg[chave]):
            cfg[chave] = os.path.normpath(os.path.join(AQUI, cfg[chave]))
    if len(sys.argv) > 1:
        cfg["pasta_imagens"] = sys.argv[1]
    if len(sys.argv) > 2:
        cfg["pasta_saida"] = sys.argv[2]
    cfg["modelo"] = os.getenv("GEMINI_MODEL", cfg["modelo"])
    return cfg


def gerar(cliente, cfg, bytes_png):
    ultimo_erro = None
    for tentativa in range(cfg["tentativas"]):
        try:
            parte = types.Part.from_bytes(data=bytes_png, mime_type="image/png")
            resposta = cliente.models.generate_content(
                model=cfg["modelo"],
                contents=["\n".join(cfg["prompt"]), parte],
                config=types.GenerateContentConfig(temperature=cfg["temperatura"]),
            )
            return resposta.text
        except Exception as erro:
            ultimo_erro = erro
            time.sleep(cfg["espera_segundos"] * (tentativa + 1))
    raise ultimo_erro


def main():
    cfg = carregar_config()
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("Defina GEMINI_API_KEY.")
    os.makedirs(cfg["pasta_saida"], exist_ok=True)
    cliente = genai.Client()

    arquivos = sorted(a for a in os.listdir(cfg["pasta_imagens"]) if a.endswith(cfg["extensao"]))
    print(f"Modelo: {cfg['modelo']} | {len(arquivos)} imagens")
    for arquivo in arquivos:
        destino = os.path.join(cfg["pasta_saida"], arquivo.rsplit(".", 1)[0] + ".txt")
        if os.path.exists(destino) and not cfg["sobrescrever"]:
            continue
        print(f"-> {arquivo}")
        try:
            with open(os.path.join(cfg["pasta_imagens"], arquivo), "rb") as f:
                texto = gerar(cliente, cfg, f.read())
            with open(destino, "w", encoding="utf-8") as f:
                f.write(texto)
        except Exception as erro:
            print(f"   não foi possível extrair: {erro}")


if __name__ == "__main__":
    main()
