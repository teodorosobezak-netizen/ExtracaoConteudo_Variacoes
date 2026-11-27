# Variação 03: Linha de comando

Usa `argparse` e `pathlib`. Opções: `--limite N`, `--forcar` (refaz as já extraídas) e `--modelo`.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>
python extrair.py --limite 5
```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
