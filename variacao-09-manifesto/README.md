# Variação 09: Manifesto com hash

Guarda em `manifesto.json` o SHA-256 de cada imagem processada. Se a imagem for recortada de novo, ela é extraída de novo automaticamente.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
