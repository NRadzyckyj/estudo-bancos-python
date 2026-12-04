# Crédito a veículos para pessoas físicas

**Pergunta.** Como a carteira e o atraso evoluíram no Itaú Unibanco, no Bradesco e no Santander Brasil quando comparamos a mesma modalidade, no mesmo período e na mesma fonte?

![Evolução da carteira de veículos e do saldo vencido a partir de 15 dias](resultados/veiculos-evolucao.png)

## Dados e recorte

- **Fonte primária.** Banco Central do Brasil, IF.data, API Olinda. Relatório 11, Carteira de crédito ativa Pessoa Física por modalidade e prazo de vencimento. O recorte usa o grupo **Veículos** para os três conglomerados prudenciais. A categoria oficial do relatório foi mantida. [Catálogo do IF.data](https://dadosabertos.bcb.gov.br/pt_BR/dataset/ifdata---dados-selecionados-de-instituies-financeiras) · [Documentação do IF.data](https://www3.bcb.gov.br/ifdata/)
- **Período.** Seis datas-base, de março de 2025 a junho de 2026. A consulta ao mesmo recorte de setembro de 2026 retornou vazia em 4 de dezembro de 2026. O comparativo consolidado do projeto usa divulgações próprias dos bancos e tem um calendário diferente.
- **Unidade.** Saldos nominais em reais na base, convertidos para R$ bilhões na carteira e R$ milhões no saldo vencido. Os códigos dos conglomerados são **C0080099** (Itaú), **C0080075** (Bradesco) e **C0080185** (Santander). [Instituições no IF.data](https://dadosabertos.bcb.gov.br/dataset/ifdata---dados-selecionados-de-instituies-financeiras/resource/a627c258-fb3c-4c59-bb68-9a66303cc9a4)
- **Medida de qualidade.** A taxa de atraso é o saldo **vencido a partir de 15 dias** (conta 23245) dividido pelo total da carteira de veículos **na mesma data-base** (conta 23251). O indicador de inadimplência de 90 dias do SCR.data usa o saldo das operações com alguma parcela vencida acima de 90 dias. O relatório 11 fornece, para essa modalidade e esses conglomerados, o campo de vencido a partir de 15 dias. As medidas têm limiares e numeradores diferentes. [Metodologia do SCR.data](https://www.bcb.gov.br/pda/desig/metodologia_versao2.pdf)
- **Auditabilidade.** O CSV guarda os saldos por código de conta e a URL de cada consulta. O programa valida paridade de datas e códigos, valores nulos, duplicatas e saldos fora da faixa. Na coleta de 4 de dezembro, a API retornou 12 duplicatas idênticas das contas selecionadas em setembro de 2025. Cada chave entrou uma vez. Uma divergência de valores para a mesma chave interrompe a execução. [Base de entrada](dados/ifdata_veiculos.csv)

A base filtrada do Banco Central mantém a licença [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) informada no catálogo do IF.data.

## Evolução anual no 2T26

| Banco | Carteira 2T25 (R$ bi) | Carteira 2T26 (R$ bi) | Crescimento anual | Atraso 15+ no 2T25 | Atraso 15+ no 2T26 | Variação anual |
|---|---:|---:|---:|---:|---:|---:|
| Itaú Unibanco | 36,52 | 35,29 | −3,35% | 2,12% | 2,14% | +0,01 p.p. |
| Bradesco | 38,03 | 48,19 | +26,70% | 2,32% | 2,39% | +0,07 p.p. |
| Santander Brasil | 77,03 | 83,85 | +8,84% | 1,45% | 2,32% | +0,86 p.p. |

Variações calculadas antes do arredondamento. A carteira no gráfico está indexada em 100 no 1T25 para comparar ritmo de crescimento. Os saldos absolutos e as variações anuais disponíveis ficam no CSV. [Série calculada](resultados/veiculos-evolucao.csv)

**O ranking de atraso mudou.** O Santander teve a menor taxa 15+ nos primeiros cinco trimestres. Na última data, o Itaú ficou em 2,14%, abaixo do Santander (2,32%) e do Bradesco (2,39%). O Bradesco teve o maior crescimento da carteira na comparação anual e, entre o 1T26 e o 2T26, a taxa recuou de 2,77% para 2,39%. O Itaú teve redução do saldo da carteira e a menor variação anual na taxa. [Série calculada](resultados/veiculos-evolucao.csv)

### Quanto mudou o estoque vencido?

Chamando de **C** o saldo da carteira e de **r** a taxa de atraso em forma decimal, o saldo vencido é **C × r**. A diferença em 12 meses é decomposta em dois termos.

1. **Efeito carteira** é a mudança de saldo da carteira multiplicada pela taxa inicial. Ele responde quanto o estoque vencido teria variado se a taxa inicial permanecesse constante.
2. **Efeito taxa** é o saldo final da carteira multiplicado pela mudança da taxa. Ele completa a diferença até o estoque vencido observado e incorpora a interação entre taxa e volume.

| Banco | Variação do saldo vencido (R$ mi) | Efeito carteira (R$ mi) | Efeito taxa (R$ mi) |
|---|---:|---:|---:|
| Itaú Unibanco | −21,2 | −26,0 | +4,8 |
| Bradesco | +269,1 | +235,2 | +33,9 |
| Santander Brasil | +823,9 | +99,0 | +725,0 |

Os componentes fecham antes do arredondamento. No Bradesco, o crescimento do tamanho da carteira responde por cerca de **87%** do aumento do saldo vencido nessa decomposição. No Santander, a alta da taxa responde por cerca de **88%**. No Itaú, a queda do saldo da carteira mais que compensou a pequena alta da taxa. É uma identidade contábil aplicada aos saldos divulgados. Ela quantifica os componentes e deixa em aberto suas causas econômicas. [Decomposição calculada](resultados/veiculos-decomposicao.csv)

### Implicação para inteligência de mercado

A pergunta para o Itaú é **quais safras de originação e segmentos de clientes explicam as trajetórias distintas de atraso em veículos?** A comparação mostra onde investigar. Para testar explicações, seria preciso acompanhar safras com a mesma idade, segmentar por perfil de cliente e observar métricas de concessão, baixas e migração de 15 para 90 dias. A base pública usada aqui agrega os saldos por conglomerado e modalidade.

## Como reproduzir

Com o ambiente do projeto instalado, rode no PowerShell.

```powershell
.\.venv\Scripts\python.exe veiculos.py
```

A execução padrão usa a base local auditada. Para consultar novamente as mesmas seis datas na API e atualizar os arquivos, rode:

```powershell
.\.venv\Scripts\python.exe veiculos.py --atualizar
```

O script [veiculos.py](veiculos.py) reúne a coleta, a validação, os cálculos e a visualização. Uma boa conferência para entrevista é reproduzir a decomposição de um banco, identificar qual termo dominou e explicar qual dado adicional seria necessário para testar a hipótese de risco por safra.
