"""
Fase 2/5 - OCR das questões do ENEM com Gemini, versão assíncrona.
Variação 08: asyncio + cliente assíncrono do google-genai (client.aio), com um
semáforo limitando quantas requisições ficam abertas ao mesmo tempo.

Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!

Uso:  python extrair.py [pasta_imagens] [pasta_saida]
      SIMULTANEAS=2 python extrair.py
"""

import asyncio
import os
import sys
from pathlib import Path

from google import genai
from google.genai import types

MODELO = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
SIMULTANEAS = int(os.getenv("SIMULTANEAS", "3"))
TENTATIVAS = 4
PROMPT = (
    "Transcreva a questão do ENEM presente na imagem, com texto-base, comando e alternativas de A a E, "
    "sem alterar palavras. Substitua cada figura/gráfico/tabela por [FIGURA: descrição completa e "
    "interpretativa]. Retorne apenas a questão."
)


async def ocr(cliente, semaforo, imagem: Path, destino: Path):
    async with semaforo:
        parte = types.Part.from_bytes(data=imagem.read_bytes(), mime_type="image/png")
        for tentativa in range(1, TENTATIVAS + 1):
            try:
                resposta = await cliente.aio.models.generate_content(model=MODELO, contents=[PROMPT, parte])
                destino.write_text(resposta.text, encoding="utf-8")
                print(f"ok     {imagem.name}")
                return True
            except Exception as erro:
                if tentativa == TENTATIVAS:
                    print(f"falhou {imagem.name}: {erro}")
                    return False
                await asyncio.sleep(5 * 2 ** (tentativa - 1))


async def main():
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("Defina a variável GEMINI_API_KEY.")
    aqui = Path(__file__).resolve().parent
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else aqui.parent / "questoes_enem"
    saida = Path(sys.argv[2]) if len(sys.argv) > 2 else aqui / "textos_extraidos"
    saida.mkdir(parents=True, exist_ok=True)

    cliente = genai.Client()
    semaforo = asyncio.Semaphore(SIMULTANEAS)
    tarefas = [
        ocr(cliente, semaforo, img, saida / f"{img.stem}.txt")
        for img in sorted(entrada.glob("*.png"))
        if not (saida / f"{img.stem}.txt").exists()
    ]
    print(f"{len(tarefas)} imagens para extrair ({SIMULTANEAS} por vez)")
    resultados = await asyncio.gather(*tarefas)
    print(f"Concluído: {sum(resultados)} ok, {len(resultados) - sum(resultados)} falhas")


if __name__ == "__main__":
    asyncio.run(main())
