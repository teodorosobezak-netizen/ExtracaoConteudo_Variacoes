# ENEM - Fase 2: Extração do Conteúdo por OCR (variações)

Fase 2/5 do projeto de categorização das questões do ENEM de acordo com a matriz de referência do exame.
A partir das imagens recortadas na Fase 1 (uma questão por imagem), usa a API do Gemini para extrair o texto
de cada questão e descrever as figuras, gerando um `.txt` por questão para a Fase 3 (Análise LLM).

Este repositório tem **10 variações** do mesmo programa, todas funcionando, cada uma com uma abordagem diferente:

| Pasta | Abordagem | O que muda |
|---|---|---|
| [variacao-01-basica](variacao-01-basica/) | Versão básica | Um laço simples sobre as imagens, uma função para chamar a API e `tenacity` para tentar de novo em caso de falha. |
| [variacao-02-classe](variacao-02-classe/) | Orientada a objetos | Toda a lógica fica na classe `ExtratorOCR`, com novas tentativas feitas à mão (espera dobrando a cada falha) e um resumo de sucessos e falhas no final. |
| [variacao-03-cli-pathlib](variacao-03-cli-pathlib/) | Linha de comando | Usa `argparse` e `pathlib`. Opções: `--limite N`, `--forcar` (refaz as já extraídas) e `--modelo`. |
| [variacao-04-paralela](variacao-04-paralela/) | Em paralelo com threads | Processa várias imagens ao mesmo tempo com `ThreadPoolExecutor`. Quantidade de threads pela variável `THREADS` (padrão 3; no plano gratuito use poucas). |
| [variacao-05-config-json](variacao-05-config-json/) | Configuração em JSON | Modelo, pastas, prompt, tentativas e temperatura ficam no `config.json`, sem precisar mexer no código. |
| [variacao-06-logging-csv](variacao-06-logging-csv/) | Log e relatório CSV | Registra tudo com o módulo `logging` (na tela e em `extracao.log`) e gera `relatorio.csv` com status, tempo e tamanho do texto de cada imagem. |
| [variacao-07-prompt-externo](variacao-07-prompt-externo/) | Prompt em arquivo separado | O prompt fica em `prompt.txt`, e cada `.txt` gerado começa com um cabeçalho dizendo a imagem, o modelo e a data da extração. |
| [variacao-08-assincrona](variacao-08-assincrona/) | Assíncrona | Usa `asyncio` e o cliente assíncrono `client.aio`, com um semáforo limitando as requisições simultâneas (variável `SIMULTANEAS`, padrão 3). |
| [variacao-09-manifesto](variacao-09-manifesto/) | Manifesto com hash | Guarda em `manifesto.json` o SHA-256 de cada imagem processada. Se a imagem for recortada de novo, ela é extraída de novo automaticamente. |
| [variacao-10-saida-estruturada](variacao-10-saida-estruturada/) | Saída estruturada (JSON) | Usa `response_schema` para o Gemini devolver texto-base, comando, alternativas e figuras separados. Salva o `.json` e monta um `.txt` a partir dele. |

As imagens de exemplo (ENEM 2024, 1º dia, caderno 1 azul) estão em `questoes_enem/` e são usadas por todas as variações.

# Especificidades técnicas
Python 3, [Google GenAI](https://pypi.org/project/google-genai/) (Gemini) e Tenacity.

# Antes de executar
```
python3 -m venv venv
source venv/bin/activate        # no Windows: venv\Scripts\activate
pip3 install -r requirements.txt
```

## Chave da API
Obter a chave no Google AI Studio: https://aistudio.google.com/app/api-keys
```
export GEMINI_API_KEY="SUA_CHAVE_AQUI"        # Linux/Mac
$env:GEMINI_API_KEY="SUA_CHAVE_AQUI"          # Windows PowerShell
```
Nunca coloque a chave dentro do código: este repositório é público.

## Modelo
Cada variação tem um modelo padrão, que pode ser trocado pela variável `GEMINI_MODEL`, por exemplo:
```
export GEMINI_MODEL="gemini-3.5-flash-lite"
```
No plano gratuito cada modelo aceita poucas requisições por dia (ex.: 20). Se aparecer o erro
`429 RESOURCE_EXHAUSTED`, troque de modelo ou espere a cota renovar. O erro `503 UNAVAILABLE`
significa que o modelo está sobrecarregado no momento.

# Fases do projeto
1) Tratamento das imagens das questões
2) **Extração do conteúdo usando OCR**
3) Análise das questões usando LLM com o conteúdo das questões, gabarito e matriz de referência
4) Alimentação de um banco de dados
5) Interface para o usuário final

Repositório geral: https://github.com/AlexandreNP9/Geral_CategorizacaoQuestoesENEM
