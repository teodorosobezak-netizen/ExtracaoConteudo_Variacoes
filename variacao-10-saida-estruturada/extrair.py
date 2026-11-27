"""
Fase 2/5 - OCR das questões do ENEM com saída estruturada.
Variação 10: pede ao Gemini um JSON (response_schema) com texto-base, comando,
alternativas e figuras separados. Salva o .json e também um .txt montado a partir dele,
no mesmo formato das outras variações.

Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!

Uso:  python extrair.py [pasta_imagens] [pasta_saida]
"""

import json
import os
import sys

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

MODELO = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

ESQUEMA = {
    "type": "OBJECT",
    "properties": {
        "texto_base": {"type": "STRING", "description": "Todo o texto de apoio, com a fonte/referência"},
        "comando": {"type": "STRING", "description": "A pergunta/comando da questão"},
        "alternativas": {
            "type": "OBJECT",
            "properties": {letra: {"type": "STRING"} for letra in "ABCDE"},
            "required": list("ABCDE"),
        },
        "figuras": {
            "type": "ARRAY",
            "description": "Descrição completa e interpretativa de cada figura, gráfico ou tabela",
            "items": {"type": "STRING"},
        },
    },
    "required": ["texto_base", "comando", "alternativas", "figuras"],
}

PROMPT = (
    "Transcreva fielmente a questão do ENEM da imagem, separando texto-base, comando e alternativas "
    "A-E. Liste em 'figuras' a descrição de cada elemento visual (vazio se não houver). Não resolva a questão."
)


@retry(stop=stop_after_attempt(4), wait=wait_exponential(min=4, max=60), reraise=True)
def extrair(cliente, caminho):
    with open(caminho, "rb") as f:
        parte = types.Part.from_bytes(data=f.read(), mime_type="image/png")
    resposta = cliente.models.generate_content(
        model=MODELO,
        contents=[PROMPT, parte],
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=ESQUEMA),
    )
    return json.loads(resposta.text)


def para_texto(dados):
    partes = [dados["texto_base"].strip()]
    partes += [f"[FIGURA: {fig.strip()}]" for fig in dados.get("figuras", []) if fig.strip()]
    partes.append(dados["comando"].strip())
    partes += [f"{letra}) {dados['alternativas'][letra].strip()}" for letra in "ABCDE"]
    return "\n\n".join(partes) + "\n"


def main():
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("Defina a variável de ambiente GEMINI_API_KEY.")
    aqui = os.path.dirname(os.path.abspath(__file__))
    entrada = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "..", "questoes_enem")
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(aqui, "textos_extraidos")
    os.makedirs(saida, exist_ok=True)
    cliente = genai.Client()

    for nome in sorted(os.listdir(entrada)):
        if not nome.endswith(".png"):
            continue
        base = os.path.join(saida, nome[:-4])
        if os.path.exists(base + ".json"):
            continue
        print(f"-> {nome}")
        try:
            dados = extrair(cliente, os.path.join(entrada, nome))
        except Exception as erro:
            print(f"   falha: {erro}")
            continue
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        with open(base + ".txt", "w", encoding="utf-8") as f:
            f.write(para_texto(dados))

    print("Extração estruturada concluída.")


if __name__ == "__main__":
    main()
