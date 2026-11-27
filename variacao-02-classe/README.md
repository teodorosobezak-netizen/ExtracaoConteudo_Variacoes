# Variação 02: Orientada a objetos

Toda a lógica fica na classe `ExtratorOCR`, com novas tentativas feitas à mão (espera dobrando a cada falha) e um resumo de sucessos e falhas no final.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
