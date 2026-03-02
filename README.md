# Gerador SIB

Gerador de XML SIB (ANS) para cancelamento de beneficiarios a partir de CSV.

## O que este projeto faz

- Le um arquivo CSV com coluna `cco`
- Normaliza o `cco` para 12 digitos (com zero a esquerda)
- Gera o XML no padrao SIB com bloco `<cancelamento>` para cada beneficiario
- Define `motivoCancelamento` (padrao `41`)
- Calcula o `hash` do epilogo no formato usado pelo layout SIB

## Requisitos

- Python 3.9+

## Uso rapido

```bash
python3 gerador_sib.py \
  --input "/caminho/beneficiarios.csv" \
  --output "/caminho/34012020260302120000.xml" \
  --sequencial 1
```

## Exemplo com dados da operadora atual

```bash
python3 gerador_sib.py \
  --input "/Users/vitorcollos/Downloads/sibachados_collos - achados_collos.csv" \
  --output "/Users/vitorcollos/Downloads/34012020260302120000.xml" \
  --sequencial 238 \
  --registro-ans 340120 \
  --cnpj 03589068000146 \
  --motivo 41
```

## Parametros principais

- `--input`: CSV de entrada (obrigatorio)
- `--output`: XML de saida (obrigatorio)
- `--sequencial`: sequencial da transacao SIB (obrigatorio)
- `--data-hora-registro`: data/hora da transacao em `YYYY-MM-DDTHH:MM:SS` (opcional; padrao agora)
- `--data-cancelamento`: data de cancelamento em `YYYY-MM-DD` (opcional; padrao hoje)
- `--motivo`: motivo de cancelamento (opcional; padrao `41`)
- `--registro-ans`: padrao `340120`
- `--cnpj`: padrao `03589068000146`
- `--nome-aplicativo`: padrao `Odontosfera`
- `--versao-aplicativo`: padrao `2011`
- `--fabricante-aplicativo`: padrao `NST e-Business`

## Formato minimo do CSV

O CSV precisa conter pelo menos a coluna `cco`.

Exemplo:

```csv
cco
9541786022
29408590501
```

## Observacoes

- O hash do epilogo e calculado como `MD5` da concatenacao de todos os textos nao vazios dos blocos `<cabecalho>` e `<mensagem>`, na ordem do documento.
- O XML e salvo com encoding `iso-8859-1` e declaracao XML.
