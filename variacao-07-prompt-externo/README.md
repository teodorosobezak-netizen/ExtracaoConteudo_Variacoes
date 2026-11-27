# Variação 07: Prompt em arquivo separado

O prompt fica em `prompt.txt`, e cada `.txt` gerado começa com um cabeçalho dizendo a imagem, o modelo e a data da extração.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
