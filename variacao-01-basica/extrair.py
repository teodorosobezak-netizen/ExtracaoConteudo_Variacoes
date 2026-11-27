# =============================================================================
# Fase 2/5 - Extração do conteúdo das questões do ENEM por OCR (Gemini)
# Variação 01: versão básica, um laço simples sobre as imagens.
#
# Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!
# =============================================================================
#
# Uso:  python extrair.py [pasta_imagens] [pasta_saida]

import os
import sys

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA_IMAGENS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "questoes_enem")
PASTA_SAIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, "textos_extraidos")
MODELO = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

PROMPT = """Você é um sistema de análise de questões do ENEM.
Extraia o conteúdo completo da imagem da questão:
1. Transcreva fielmente todo o texto (texto-base, enunciado, alternativas A a E, fontes).
2. Se houver figura, gráfico, tabela, mapa ou charge, descreva-a no ponto em que aparece,
   no formato [FIGURA: descrição completa e interpretativa].
3. Não escreva introdução nem conclusão, apenas o conteúdo da questão."""


@retry(stop=stop_after_attempt(4), wait=wait_exponential(min=4, max=60), reraise=True)
def extrair_texto(cliente, caminho_imagem):
    with open(caminho_imagem, "rb") as f:
        imagem = types.Part.from_bytes(data=f.read(), mime_type="image/png")
    resposta = cliente.models.generate_content(model=MODELO, contents=[PROMPT, imagem])
    return resposta.text


def main():
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("Defina a variável de ambiente GEMINI_API_KEY antes de rodar.")

    cliente = genai.Client()
    os.makedirs(PASTA_SAIDA, exist_ok=True)

    imagens = sorted(f for f in os.listdir(PASTA_IMAGENS) if f.lower().endswith(".png"))
    print(f"{len(imagens)} imagens encontradas em {PASTA_IMAGENS}")

    for nome in imagens:
        saida = os.path.join(PASTA_SAIDA, nome[:-4] + ".txt")
        if os.path.exists(saida):
            print(f"  já existe: {nome}")
            continue
        print(f"-> {nome}")
        try:
            texto = extrair_texto(cliente, os.path.join(PASTA_IMAGENS, nome))
            with open(saida, "w", encoding="utf-8") as f:
                f.write(texto)
        except Exception as erro:
            print(f"   FALHA: {erro}")

    print("Fim.")


if __name__ == "__main__":
    main()
