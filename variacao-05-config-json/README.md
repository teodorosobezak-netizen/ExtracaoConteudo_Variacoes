# Variação 05: Configuração em JSON

Modelo, pastas, prompt, tentativas e temperatura ficam no `config.json`, sem precisar mexer no código.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
