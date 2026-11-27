"""
Fase 2/5 - OCR das questões do ENEM com Gemini.
Variação 02: orientada a objetos (classe ExtratorOCR).

Ola professor alexandre, nos so copiamos o que o Teodoro mandou e nao editamos nada... Muito feio né?!

Uso:  python extrair.py [pasta_imagens] [pasta_saida]
"""

import os
import sys
import time

from google import genai
from google.genai import types


class ExtratorOCR:
    PROMPT = (
        "Transcreva integralmente a questão do ENEM desta imagem: texto-base, comando e as "
        "alternativas A, B, C, D e E, mantendo a ordem. Onde houver imagem, gráfico, tabela ou "
        "charge, insira [FIGURA: descrição detalhada do que ela mostra e do que significa]. "
        "Responda apenas com a transcrição."
    )

    def __init__(self, pasta_entrada, pasta_saida, modelo="gemini-3.6-flash", tentativas=4):
        self.pasta_entrada = pasta_entrada
        self.pasta_saida = pasta_saida
        self.modelo = modelo
        self.tentativas = tentativas
        self.cliente = genai.Client()
        self.sucessos = 0
        self.falhas = []
        os.makedirs(pasta_saida, exist_ok=True)

    def imagens(self):
        return sorted(n for n in os.listdir(self.pasta_entrada) if n.lower().endswith(".png"))

    def _chamar_api(self, dados_imagem):
        espera = 5
        for tentativa in range(1, self.tentativas + 1):
            try:
                parte = types.Part.from_bytes(data=dados_imagem, mime_type="image/png")
                return self.cliente.models.generate_content(model=self.modelo, contents=[self.PROMPT, parte]).text
            except Exception as erro:
                if tentativa == self.tentativas:
                    raise
                print(f"   tentativa {tentativa} falhou ({erro}); aguardando {espera}s")
                time.sleep(espera)
                espera *= 2

    def processar(self, nome):
        destino = os.path.join(self.pasta_saida, os.path.splitext(nome)[0] + ".txt")
        if os.path.exists(destino):
            return
        with open(os.path.join(self.pasta_entrada, nome), "rb") as f:
            texto = self._chamar_api(f.read())
        with open(destino, "w", encoding="utf-8") as f:
            f.write(texto)
        self.sucessos += 1

    def executar(self):
        for nome in self.imagens():
            print(f"-> {nome}")
            try:
                self.processar(nome)
            except Exception as erro:
                self.falhas.append(nome)
                print(f"   FALHA: {erro}")
        print(f"\n{self.sucessos} extraídas, {len(self.falhas)} falhas {self.falhas or ''}")


if __name__ == "__main__":
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("ERRO: variável GEMINI_API_KEY não definida.")
    aqui = os.path.dirname(os.path.abspath(__file__))
    entrada = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "..", "questoes_enem")
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(aqui, "textos_extraidos")
    ExtratorOCR(entrada, saida, modelo=os.getenv("GEMINI_MODEL", "gemini-3.6-flash")).executar()
