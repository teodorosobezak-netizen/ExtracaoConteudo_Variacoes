"""
Fase 2/5 - Extração de conteúdo (OCR) das questões do ENEM.
Variação 09: guarda um manifesto.json com o hash de cada imagem já processada.
Se uma imagem for recortada de novo (o arquivo muda), ela é reextraída
automaticamente; se não mudou, é pulada.

Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!

Uso:  python extrair.py [pasta_imagens] [pasta_saida]
"""

import hashlib
import json
import os
import sys
from dataclasses import asdict, dataclass
from datetime import datetime

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

MODELO = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
PROMPT = """Transcreva integralmente a questão do ENEM da imagem.
Inclua texto-base, fonte, comando e as cinco alternativas (A-E) na ordem.
Quando houver figura, gráfico ou tabela, descreva no local: [FIGURA: descrição detalhada].
Não adicione explicações."""


@dataclass
class Registro:
    imagem: str
    sha256: str
    arquivo_texto: str
    modelo: str
    data: str


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


class Manifesto:
    def __init__(self, caminho):
        self.caminho = caminho
        self.dados = {}
        if os.path.exists(caminho):
            with open(caminho, encoding="utf-8") as f:
                self.dados = json.load(f)

    def precisa_processar(self, nome, hash_atual, pasta_saida):
        reg = self.dados.get(nome)
        return not reg or reg["sha256"] != hash_atual or not os.path.exists(os.path.join(pasta_saida, reg["arquivo_texto"]))

    def registrar(self, registro: Registro):
        self.dados[registro.imagem] = asdict(registro)
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=2)


@retry(stop=stop_after_attempt(4), wait=wait_exponential(min=4, max=60), reraise=True)
def extrair(cliente, caminho):
    with open(caminho, "rb") as f:
        parte = types.Part.from_bytes(data=f.read(), mime_type="image/png")
    return cliente.models.generate_content(model=MODELO, contents=[PROMPT, parte]).text


def main():
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY ausente.")
    aqui = os.path.dirname(os.path.abspath(__file__))
    entrada = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "..", "questoes_enem")
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(aqui, "textos_extraidos")
    os.makedirs(saida, exist_ok=True)

    manifesto = Manifesto(os.path.join(saida, "manifesto.json"))
    cliente = genai.Client()

    for nome in sorted(n for n in os.listdir(entrada) if n.endswith(".png")):
        caminho = os.path.join(entrada, nome)
        hash_atual = sha256(caminho)
        if not manifesto.precisa_processar(nome, hash_atual, saida):
            continue
        print(f"-> {nome}")
        try:
            texto = extrair(cliente, caminho)
        except Exception as erro:
            print(f"   erro: {erro}")
            continue
        arquivo_texto = nome[:-4] + ".txt"
        with open(os.path.join(saida, arquivo_texto), "w", encoding="utf-8") as f:
            f.write(texto)
        manifesto.registrar(Registro(nome, hash_atual, arquivo_texto, MODELO, datetime.now().isoformat(timespec="seconds")))

    print(f"Manifesto com {len(manifesto.dados)} imagens em {manifesto.caminho}")


if __name__ == "__main__":
    main()
