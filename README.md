# Comparação de resultados bancários em Python

Como evoluíram a rentabilidade, a carteira de crédito e a inadimplência do Itaú Unibanco, do Bradesco e do Santander Brasil no 3T26? O estudo usa o 3T25 para a comparação anual e o 2T26 para a comparação trimestral.

**Aprofundamento por modalidade.** A [análise de crédito a veículos para pessoas físicas](VEICULOS.md) compara seis trimestres de carteira e atraso usando a API do IF.data. O estudo decompõe a variação do saldo vencido em efeitos de volume e taxa e inclui uma série reproduzível em Python.

## Como reproduzir

Com Python 3.11 ou superior, abra o terminal nesta pasta. No Windows, use `py` no lugar de `python` se esse for o comando disponível.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analise.py
```

O programa lê `dados/indicadores.csv`, verifica se cada banco tem uma observação por período, calcula as variações e gera `resultados/comparativo.csv` e `resultados/indicadores-3t26.png`. Os números de entrada foram transcritos das divulgações oficiais para que a execução seja reproduzível sem consultar a internet. O campo `fonte_id` liga cada observação à fonte abaixo.

## Roteiro de leitura do código

1. Em `main()`, acompanhe a sequência de leitura dos dados, cálculo, exportação e geração dos gráficos.
2. Em `ler_indicadores()`, veja como a chave `(banco, trimestre)` permite localizar a observação certa. A função usa `Decimal` para os valores e verifica duplicatas, períodos ausentes e valores inválidos.
3. Em `calcular_comparativo()`, acompanhe a carteira do Bradesco. A divisão de 1.149.547 por 1.034.238, seguida de menos 1 e vezes 100, dá aproximadamente 11,1% de crescimento anual. Para o atraso, a diferença entre 4,6% e 4,1% dá +0,5 p.p.
4. Em `salvar_tabela()` e `salvar_graficos()`, veja como o mesmo resultado alimenta o CSV e a figura. As barras mostram os indicadores de 3T26 e o crescimento da carteira em relação ao 3T25. A tabela também guarda a comparação com o 2T26.

## Como ler os números

| Indicador | O que mede | Como comparar |
|---|---|---|
| ROE ou ROAE anualizado | Retorno trimestral sobre o patrimônio médio segundo a métrica gerencial divulgada pelo banco, expressa em base anualizada. | A diferença entre duas taxas sai em pontos percentuais (p.p.). Por exemplo, 23,6% menos 23,3% dá +0,3 p.p. |
| Carteira de crédito | Saldo de crédito no fim do período, na definição ampliada divulgada pelo banco. | Calcule `(saldo atual / saldo anterior - 1) × 100`. Use setembro de 2025 para a comparação anual. A base guarda valores em R$ milhões. A saída apresenta o saldo em R$ bilhões. |
| Inadimplência acima de 90 dias | Parcela da carteira de referência classificada como atrasada há mais de 90 dias, conforme a divulgação do banco. | Compare em p.p. Use a taxa publicada porque a carteira que serve de denominador pode ter escopo diferente da carteira ampliada apresentada para crescimento. |

Parâmetros como carteira, garantias e títulos podem ter perímetros distintos entre os bancos. O Itaú reporta o consolidado, com operações no exterior, e registrou transferência de ativos do varejo na Colômbia em julho de 2026. O ROAE trimestral do Bradesco inclui o efeito do aumento de capital. Já o ROAE recorrente do Santander Brasil exclui ágio. O comparativo usa o número divulgado por cada banco e preserva essas diferenças na interpretação. [Relatório do Itaú](https://www.sec.gov/Archives/edgar/data/1132597/000113259726000278/managementdiscussionanda.htm) · [Relatório do Bradesco](https://www.sec.gov/Archives/edgar/data/1160330/000129281426004994/bbdpr3q26_6k.htm) · [Informe do Santander Brasil](https://filemanager-cdn.mziq.com/published/a2595886-9fbb-4339-8a38-71d6ce7c7d36/aded46c5-a172-483a-99ed-203137939fac)

## Resultados

| Banco | Carteira 3T26 (R$ bi) | Carteira a/a | ROE ou ROAE 3T26 | ROE ou ROAE a/a | Inadimplência 3T26 | Inadimplência a/a |
|---|---:|---:|---:|---:|---:|---:|
| Itaú Unibanco | 1.544,4 | +10,2% | 23,6% | +0,3 p.p. | 2,0% | +0,1 p.p. |
| Bradesco | 1.149,5 | +11,1% | 15,6% | +0,9 p.p. | 4,6% | +0,5 p.p. |
| Santander Brasil | 721,3 | +4,7% | 11,9% | −5,6 p.p. | 3,4% | +0,6 p.p. |

![Três gráficos com os indicadores divulgados no 3T26](resultados/indicadores-3t26.png)

- **Itaú** apresentou o maior ROE publicado e a menor inadimplência divulgada entre os três no 3T26. A carteira cresceu 10,2% na comparação anual e a inadimplência subiu 0,1 p.p. Na comparação trimestral, o ROE recuou de 24,3% para 23,6%. [Relatório do Itaú](https://www.sec.gov/Archives/edgar/data/1132597/000113259726000278/managementdiscussionanda.htm)
- **Bradesco** publicou o maior crescimento anual da carteira, 11,1%. O ROAE avançou 0,9 p.p. no ano, e o atraso acima de 90 dias aumentou 0,5 p.p. A combinação motiva investigar quanto do crescimento veio de cada segmento de crédito. [Relatório do Bradesco](https://www.sec.gov/Archives/edgar/data/1160330/000129281426004994/bbdpr3q26_6k.htm)
- **Santander Brasil** teve a maior queda anual do ROAE na amostra, de 17,5% para 11,9%, enquanto a inadimplência avançou 0,6 p.p. O relatório aponta efeitos de composição na margem com clientes e crescimento do crédito em grandes empresas, elementos a separar numa análise dos resultados. [Informe do Santander Brasil](https://filemanager-cdn.mziq.com/published/a2595886-9fbb-4339-8a38-71d6ce7c7d36/aded46c5-a172-483a-99ed-203137939fac)

### Contexto macroeconômico e pergunta para o Itaú

A meta Selic estava em 15,00% a.a. no fim de setembro de 2025 e em 13,75% a.a. no fim de setembro de 2026. A mudança dá contexto ao custo do crédito. Dois trimestres de referência e três bancos não permitem isolar o efeito dos juros sobre o atraso observado. Composição da carteira, política de concessão e renegociações também podem influenciar o resultado. [Histórico de decisões do Copom](https://www.bcb.gov.br/controleinflacao/comunicadoscopom/cronologicos)

**Pergunta para investigar.** Em quais segmentos, como crédito imobiliário, consignado ou pequenas empresas, a diferença de inadimplência do Itaú persiste quando se compara a mesma modalidade, geografia e data? Esse recorte ajuda a investigar se a diferença consolidada se concentra em alguns produtos ou se aparece de forma mais ampla. O Banco Central documenta os recortes disponíveis no IF.data. [IF.data](https://www3.bcb.gov.br/ifdata/)

## Fontes para auditar a base

| ID no CSV | Divulgação e localização |
|---|---|
| `itau_3t26` | [Itaú Unibanco, Análise Gerencial 3T26](https://www.sec.gov/Archives/edgar/data/1132597/000113259726000278/managementdiscussionanda.htm), p. 5, tabela de indicadores. ROE consolidado, carteira total com garantias e títulos privados, e inadimplência total acima de 90 dias. |
| `bradesco_3t26` | [Bradesco, Relatório de Análise Econômica e Financeira 3T26](https://www.sec.gov/Archives/edgar/data/1160330/000129281426004994/bbdpr3q26_6k.htm). No gráfico **ROAE** use a série trimestral com efeito do aumento de capital. Para carteira e atraso, procure **Expanded Loan Portfolio by Client Profile, Product and Currency** e **Delinquency Ratios**. |
| `santander_3t26` | [Santander Brasil, Informe de Resultados 3T26](https://filemanager-cdn.mziq.com/published/a2595886-9fbb-4339-8a38-71d6ce7c7d36/aded46c5-a172-483a-99ed-203137939fac#page=5), p. 5, **Sumário executivo**. ROAE gerencial recorrente anualizado excluindo ágio, carteira ampliada e inadimplência acima de 90 dias. |

## Exercício para consolidar a análise

1. Confira os nove valores de carteira do CSV nos relatórios e reproduza a variação anual de um banco com uma calculadora.
2. Use o CSV de saída para explicar por que +0,5 p.p. de inadimplência e +11,1% de crescimento de carteira medem movimentos distintos.
3. Escolha um segmento de crédito e verifique os escopos dos três bancos antes de acrescentar uma conclusão. Escreva em três frases o que observou, uma hipótese e qual dado ainda precisa confirmar.

Depois de reproduzir o estudo e validar a interpretação, adapte a frase abaixo para descrever no currículo as etapas que você executou.

> Comparei os resultados trimestrais de Itaú, Bradesco e Santander Brasil em Python. Validei indicadores públicos de rentabilidade, crédito e inadimplência e sintetizei os resultados em uma análise comparativa com gráficos.
