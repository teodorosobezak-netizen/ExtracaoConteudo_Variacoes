# Variação 08: Assíncrona

Usa `asyncio` e o cliente assíncrono `client.aio`, com um semáforo limitando as requisições simultâneas (variável `SIMULTANEAS`, padrão 3).

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
