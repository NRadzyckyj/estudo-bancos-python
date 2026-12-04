"""Compara a carteira de veículos para pessoas físicas no IF.data."""

import argparse
import csv
import json
from decimal import Decimal
from urllib.parse import quote, urlencode
from urllib.request import urlopen

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from analise import PASTA, salvar_tabela, variacao_percentual


ENDPOINT = (
    "https://olinda.bcb.gov.br/olinda/servico/IFDATA/versao/v1/odata/"
    "IfDataValores(AnoMes=@AnoMes,TipoInstituicao=@TipoInstituicao,Relatorio=@Relatorio)"
)
CONGLOMERADOS = {
    "C0080099": "Itaú Unibanco",
    "C0080075": "Bradesco",
    "C0080185": "Santander Brasil",
}
DATA_BASES = ("202503", "202506", "202509", "202512", "202603", "202606")
CONTAS = {"23251": "Total", "23245": "Vencido a Partir de 15 Dias"}
BASE_LOCAL = PASTA / "dados" / "ifdata_veiculos.csv"
BILHAO = Decimal("1000000000")
MILHAO = Decimal("1000000")


def url_ifdata(data_base):
    bancos = " or ".join(f"CodInst eq '{codigo}'" for codigo in CONGLOMERADOS)
    params = {
        "@AnoMes": data_base,
        "@TipoInstituicao": "1",
        "@Relatorio": "'11'",
        "$filter": f"({bancos}) and Grupo eq 'Veículos'",
        "$top": "200",
        "$format": "json",
    }
    return f"{ENDPOINT}?{urlencode(params, quote_via=quote)}"


def baixar_base():
    linhas = []
    for data_base in DATA_BASES:
        url = url_ifdata(data_base)
        with urlopen(url, timeout=25) as response:
            registros = json.load(response, parse_float=Decimal)["value"]

        for registro in registros:
            conta = registro["Conta"]
            if conta not in CONTAS:
                continue
            if (
                registro["AnoMes"] != data_base
                or registro["TipoInstituicao"] != 1
                or registro["NumeroRelatorio"] != "11"
                or registro["Grupo"] != "Veículos"
                or registro["NomeColuna"] != CONTAS[conta]
                or registro["Saldo"] is None
            ):
                raise ValueError(f"Registro incompatível com o recorte: {data_base}, {conta}")
            linhas.append({
                "data_base": data_base,
                "codigo_conglomerado": registro["CodInst"],
                "conta_ifdata": conta,
                "saldo_rs": str(registro["Saldo"]),
                "url_fonte": url,
            })
    return linhas


def validar_e_indexar(linhas):
    saldos = {}
    distintos = {}
    for linha in linhas:
        data_base = linha["data_base"]
        codigo = linha["codigo_conglomerado"]
        conta = linha["conta_ifdata"]
        chave = data_base, codigo, conta
        saldo = Decimal(linha["saldo_rs"])
        if not saldo.is_finite() or saldo < 0:
            raise ValueError(f"Saldo inválido: {chave}")
        if linha["url_fonte"] != url_ifdata(data_base):
            raise ValueError(f"Fonte incompatível com a data-base: {chave}")
        if chave in saldos:
            if saldos[chave] != saldo:
                raise ValueError(f"Duplicatas com valores divergentes: {chave}")
            continue
        saldos[chave] = saldo
        distintos[chave] = linha

    esperados = {
        (data_base, codigo, conta)
        for data_base in DATA_BASES
        for codigo in CONGLOMERADOS
        for conta in CONTAS
    }
    if saldos.keys() != esperados:
        raise ValueError(f"Série incompleta ou inesperada: {sorted(esperados ^ saldos.keys())}")
    for data_base in DATA_BASES:
        for codigo in CONGLOMERADOS:
            carteira = saldos[data_base, codigo, "23251"]
            vencido = saldos[data_base, codigo, "23245"]
            if carteira <= 0 or vencido > carteira:
                raise ValueError(f"Carteira ou saldo vencido inconsistente: {data_base}, {codigo}")
    return saldos, [distintos[chave] for chave in sorted(distintos)]


def calcular_series(saldos):
    linhas = []
    for codigo, banco in CONGLOMERADOS.items():
        base = saldos[DATA_BASES[0], codigo, "23251"]
        for posicao, data_base in enumerate(DATA_BASES):
            carteira = saldos[data_base, codigo, "23251"]
            vencido = saldos[data_base, codigo, "23245"]
            taxa = vencido / carteira * 100
            ano_anterior = str(int(data_base) - 100)
            chave_anual = ano_anterior, codigo, "23251"
            crescimento_anual = ""
            delta_atraso_anual = ""
            if chave_anual in saldos:
                carteira_anterior = saldos[chave_anual]
                taxa_anterior = saldos[ano_anterior, codigo, "23245"] / carteira_anterior * 100
                crescimento_anual = variacao_percentual(carteira, carteira_anterior)
                delta_atraso_anual = taxa - taxa_anterior
            mes = int(data_base[4:])
            linhas.append({
                "banco": banco,
                "data_base": data_base,
                "trimestre": f"{mes // 3}T{data_base[2:4]}",
                "carteira_rs_bilhoes": carteira / BILHAO,
                "carteira_indice_base_1t25": carteira / base * 100,
                "saldo_vencido_15d_rs_milhoes": vencido / MILHAO,
                "atraso_15d_pct": taxa,
                "crescimento_carteira_anual_pct": crescimento_anual,
                "variacao_atraso_anual_pp": delta_atraso_anual,
            })
    return linhas


def decompor_vencidos(saldos):
    """Atribui aritmeticamente a variação anual do estoque vencido."""
    inicio, fim = "202506", "202606"
    linhas = []
    for codigo, banco in CONGLOMERADOS.items():
        carteira_inicial = saldos[inicio, codigo, "23251"]
        carteira_final = saldos[fim, codigo, "23251"]
        atraso_inicial = saldos[inicio, codigo, "23245"]
        atraso_final = saldos[fim, codigo, "23245"]
        taxa_inicial = atraso_inicial / carteira_inicial
        taxa_final = atraso_final / carteira_final

        # Contrafactual aritmético com a taxa de atraso inicial constante.
        efeito_carteira = (carteira_final - carteira_inicial) * taxa_inicial
        efeito_taxa = carteira_final * (taxa_final - taxa_inicial)
        linhas.append({
            "banco": banco,
            "inicio": inicio,
            "fim": fim,
            "variacao_saldo_vencido_rs_milhoes": (atraso_final - atraso_inicial) / MILHAO,
            "efeito_carteira_rs_milhoes": efeito_carteira / MILHAO,
            "efeito_taxa_rs_milhoes": efeito_taxa / MILHAO,
        })
    return linhas


def salvar_grafico(linhas, caminho):
    figura = Figure(figsize=(11.5, 5), facecolor="#f6f8fc")
    FigureCanvasAgg(figura)
    eixos = figura.subplots(1, 2)
    figura.subplots_adjust(left=0.08, right=0.976, bottom=0.29, top=0.73, wspace=0.26)
    figura.text(0.05, 0.92, "Crédito a veículos para pessoas físicas",
                fontsize=21, weight="bold", color="#14243b")
    figura.text(0.05, 0.853, "Conglomerados prudenciais | 1T25 a 2T26",
                fontsize=11, color="#43536a")
    paineis = (
        ("carteira_indice_base_1t25", "Evolução da carteira · 1T25 = 100", 0),
        ("atraso_15d_pct", "Saldo vencido a partir de 15 dias / carteira", 1),
    )
    cores = ("#124c80", "#1f7166", "#a7481e")
    for eixo, (metrica, titulo, decimais) in zip(eixos, paineis, strict=True):
        eixo.set_title(titulo, loc="left", pad=12, fontsize=11, color="#14243b", weight="bold")
        for banco, cor in zip(CONGLOMERADOS.values(), cores, strict=True):
            banco_linhas = [linha for linha in linhas if linha["banco"] == banco]
            eixo.plot(
                [linha["trimestre"] for linha in banco_linhas],
                [linha[metrica] for linha in banco_linhas],
                label=banco, color=cor, marker="o", linewidth=2.2,
            )
        eixo.yaxis.set_major_formatter(FuncFormatter(
            lambda valor, _, decimais=decimais: f"{valor:.{decimais}f}".replace(".", ",")
            + ("%" if decimais else "")
        ))
        eixo.set_facecolor("#f6f8fc")
        eixo.grid(axis="y", color="#d8e1ec", linewidth=0.8)
        eixo.set_axisbelow(True)
        eixo.tick_params(axis="both", length=0, pad=7, labelsize=9, colors="#43536a")
        for borda in eixo.spines.values():
            borda.set_visible(False)
    marcadores, nomes = eixos[0].get_legend_handles_labels()
    figura.legend(marcadores, nomes, loc="lower center", bbox_to_anchor=(0.5, 0.147),
                  ncols=3, frameon=False)
    figura.text(0.05, 0.075, "Banco Central do Brasil · IF.data · Relatório 11, grupo Veículos",
                color="#43536a", fontsize=9)
    figura.text(0.05, 0.032, "A taxa de atraso é a parcela do saldo da carteira vencida a partir de 15 dias.",
                color="#43536a", fontsize=9)
    figura.savefig(caminho, dpi=175, facecolor=figura.get_facecolor())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atualizar", action="store_true", help="Consulta a API e regrava a base local.")
    args = parser.parse_args()
    if args.atualizar:
        baixados = baixar_base()
        saldos, distintos = validar_e_indexar(baixados)
        salvar_tabela(distintos, BASE_LOCAL)
        print(f"IF.data: {len(distintos)} saldos validados, {len(baixados) - len(distintos)} duplicatas idênticas.")
    else:
        with BASE_LOCAL.open(encoding="utf-8", newline="") as arquivo:
            saldos, _ = validar_e_indexar(csv.DictReader(arquivo))
    linhas = calcular_series(saldos)
    saida = PASTA / "resultados"
    saida.mkdir(exist_ok=True)
    salvar_tabela(linhas, saida / "veiculos-evolucao.csv")
    salvar_tabela(decompor_vencidos(saldos), saida / "veiculos-decomposicao.csv")
    salvar_grafico(linhas, saida / "veiculos-evolucao.png")
    print(f"Comparação concluída: {len(linhas)} observações em {saida}")


if __name__ == "__main__":
    main()
