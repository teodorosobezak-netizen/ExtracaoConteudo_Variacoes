# Variação 06: Log e relatório CSV

Registra tudo com o módulo `logging` (na tela e em `extracao.log`) e gera `relatorio.csv` com status, tempo e tamanho do texto de cada imagem.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
