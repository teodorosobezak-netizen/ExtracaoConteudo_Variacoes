#!/usr/bin/env python3
# -----------------------------------------------------------------------------
# Fase 2/5 - Extração de conteúdo (OCR) das questões do ENEM
# Variação 03: linha de comando com argparse + pathlib.
# Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!
# -----------------------------------------------------------------------------
"""
Exemplos:
    python extrair.py
    python extrair.py ../questoes_enem saida --limite 5
    python extrair.py --forcar --modelo gemini-3.5-flash
"""

import argparse
import os
import sys
from pathlib import Path

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

AQUI = Path(__file__).resolve().parent

INSTRUCOES = """Tarefa: OCR de questão do ENEM.
- Copie o texto exatamente como está na imagem, incluindo as alternativas (A) a (E).
- Para cada elemento visual (figura, gráfico, tabela, mapa, tirinha), escreva
  [FIGURA: descrição completa e técnica] no lugar onde ele aparece.
- Saída: somente o conteúdo da questão, sem comentários seus."""


def argumentos():
    p = argparse.ArgumentParser(description="OCR das questões do ENEM com Gemini")
    p.add_argument("entrada", nargs="?", type=Path, default=AQUI.parent / "questoes_enem")
    p.add_argument("saida", nargs="?", type=Path, default=AQUI / "textos_extraidos")
    p.add_argument("--modelo", default=os.getenv("GEMINI_MODEL", "gemini-3.6-flash"))
    p.add_argument("--limite", type=int, default=0, help="processa no máximo N imagens")
    p.add_argument("--forcar", action="store_true", help="refaz imagens já extraídas")
    return p.parse_args()


@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=2, min=4, max=60), reraise=True)
def ocr(cliente, modelo, imagem: Path) -> str:
    parte = types.Part.from_bytes(data=imagem.read_bytes(), mime_type="image/png")
    return cliente.models.generate_content(model=modelo, contents=[INSTRUCOES, parte]).text


def main():
    args = argumentos()
    if "GEMINI_API_KEY" not in os.environ:
        sys.exit("Configure GEMINI_API_KEY primeiro.")
    if not args.entrada.is_dir():
        sys.exit(f"Pasta de entrada não encontrada: {args.entrada}")

    args.saida.mkdir(parents=True, exist_ok=True)
    cliente = genai.Client()
    pendentes = [
        img for img in sorted(args.entrada.glob("*.png"))
        if args.forcar or not (args.saida / f"{img.stem}.txt").exists()
    ]
    if args.limite:
        pendentes = pendentes[: args.limite]

    ok = 0
    for i, img in enumerate(pendentes, 1):
        print(f"[{i}/{len(pendentes)}] {img.name}")
        try:
            (args.saida / f"{img.stem}.txt").write_text(ocr(cliente, args.modelo, img), encoding="utf-8")
            ok += 1
        except Exception as erro:
            print(f"    erro: {erro}")
    print(f"Concluído: {ok}/{len(pendentes)} imagens extraídas para {args.saida}")


if __name__ == "__main__":
    main()
