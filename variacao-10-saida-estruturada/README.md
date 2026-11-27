# Variação 10: Saída estruturada (JSON)

Usa `response_schema` para o Gemini devolver texto-base, comando, alternativas e figuras separados. Salva o `.json` e monta um `.txt` a partir dele.

## Executar
De dentro desta pasta:
```
python extrair.py
```
Por padrão lê as imagens de `../questoes_enem` e salva em `textos_extraidos/`. Para usar outras pastas:
```
python extrair.py <pasta_imagens> <pasta_saida>```
Imagens que já têm o `.txt` são puladas, então dá para interromper e continuar depois.
