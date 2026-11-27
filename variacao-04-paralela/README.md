# Variação 04: Em paralelo com threads

Processa várias imagens ao mesmo tempo com `ThreadPoolExecutor`. Quantidade de threads pela variável `THREADS` (padrão 3; no plano gratuito use poucas).

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
