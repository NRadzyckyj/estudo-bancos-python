"""Compara indicadores publicados pelos três bancos e gera tabela e figura."""

import csv
from decimal import Decimal
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


PASTA = Path(__file__).resolve().parent
BANCOS = ("Itaú Unibanco", "Bradesco", "Santander Brasil")
TRIMESTRES = ("3T25", "2T26", "3T26")
METRICAS = ("carteira_rs_milhoes", "roe_pct", "inadimplencia_90d_pct")


def ler_indicadores(caminho):
    """Indexa as observações por banco e trimestre e valida a cobertura."""
    indicadores = {}
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            chave = linha["banco"], linha["trimestre"]
            if chave in indicadores:
                raise ValueError(f"Observação duplicada: {chave}")
            valores = {metrica: Decimal(linha[metrica]) for metrica in METRICAS}
            if any(not valor.is_finite() for valor in valores.values()):
                raise ValueError(f"Indicador inválido: {chave}")
            if valores["carteira_rs_milhoes"] <= 0 or not linha["fonte_id"]:
                raise ValueError(f"Carteira ou fonte inválida: {chave}")
            if not 0 <= valores["inadimplencia_90d_pct"] <= 100:
                raise ValueError(f"Inadimplência fora do intervalo de 0 a 100%: {chave}")
            indicadores[chave] = valores

    chaves_esperadas = {(banco, periodo) for banco in BANCOS for periodo in TRIMESTRES}
    if indicadores.keys() != chaves_esperadas:
        raise ValueError("A base deve conter os três trimestres para os três bancos.")
    return indicadores


def variacao_percentual(atual, base):
    """Variação relativa de um saldo monetário, em porcentagem."""
    return (atual / base - 1) * 100


def calcular_comparativo(indicadores):
    linhas = []
    for banco in BANCOS:
        ano_anterior = indicadores[banco, "3T25"]
        trimestre_anterior = indicadores[banco, "2T26"]
        atual = indicadores[banco, "3T26"]
        saldo = atual["carteira_rs_milhoes"]
        linhas.append({
            "banco": banco,
            "carteira_3t26_rs_bilhoes": saldo / 1000,
            "crescimento_carteira_anual_pct": variacao_percentual(
                saldo, ano_anterior["carteira_rs_milhoes"]
            ),
            "crescimento_carteira_trimestral_pct": variacao_percentual(
                saldo, trimestre_anterior["carteira_rs_milhoes"]
            ),
            "roe_3t26_pct": atual["roe_pct"],
            "variacao_roe_anual_pp": atual["roe_pct"] - ano_anterior["roe_pct"],
            "variacao_roe_trimestral_pp": atual["roe_pct"] - trimestre_anterior["roe_pct"],
            "inadimplencia_90d_3t26_pct": atual["inadimplencia_90d_pct"],
            "variacao_inadimplencia_anual_pp": (
                atual["inadimplencia_90d_pct"] - ano_anterior["inadimplencia_90d_pct"]
            ),
            "variacao_inadimplencia_trimestral_pp": (
                atual["inadimplencia_90d_pct"] - trimestre_anterior["inadimplencia_90d_pct"]
            ),
        })
    return linhas


def salvar_tabela(linhas, caminho):
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        campos = linhas[0].keys()
        writer = csv.DictWriter(arquivo, fieldnames=campos)
        writer.writeheader()
        for linha in linhas:
            writer.writerow({
                campo: f"{valor:.4f}" if isinstance(valor, Decimal) else valor
                for campo, valor in linha.items()
            })


def salvar_graficos(linhas, caminho):
    figura = Figure(figsize=(11.5, 4.9), facecolor="#f6f8fc")
    FigureCanvasAgg(figura)
    eixos = figura.subplots(1, 3)
    figura.subplots_adjust(left=0.053, right=0.979, bottom=0.24, top=0.72, wspace=0.31)
    figura.text(0.053, 0.92, "Rentabilidade, crédito e inadimplência",
                color="#14243b", fontsize=21, weight="bold")
    figura.text(0.053, 0.849, "Itaú Unibanco, Bradesco e Santander Brasil | 3º trimestre de 2026",
                color="#43536a", fontsize=11)

    paineis = (
        ("roe_3t26_pct", "ROE ou ROAE anualizado", "Rentabilidade sobre o patrimônio médio"),
        ("crescimento_carteira_anual_pct", "Crescimento da carteira", "3T26 em relação ao 3T25"),
        ("inadimplencia_90d_3t26_pct", "Inadimplência > 90 dias", "Taxa divulgada por cada banco"),
    )
    cores = ("#124c80", "#1f7166", "#a7481e")
    rotulos = ("Itaú", "Bradesco", "Santander")
    for eixo, (campo, titulo, subtitulo) in zip(eixos, paineis, strict=True):
        valores = [float(linha[campo]) for linha in linhas]
        barras = eixo.bar(rotulos, valores, color=cores, width=0.55, zorder=3)
        eixo.bar_label(barras, labels=[f"{v:.1f}%".replace(".", ",") for v in valores],
                       padding=4, color="#14243b", weight="bold", fontsize=10)
        eixo.text(0, 1.16, titulo, transform=eixo.transAxes,
                  color="#14243b", fontsize=11, weight="bold")
        eixo.text(0, 1.07, subtitulo, transform=eixo.transAxes,
                  color="#43536a", fontsize=8.7)
        eixo.set_ylim(0, max(valores) * 1.25)
        eixo.set_facecolor("#f6f8fc")
        eixo.set_yticks([])
        eixo.tick_params(axis="x", length=0, pad=8, labelsize=9, colors="#2b3b50")
        for borda in ("left", "right", "top"):
            eixo.spines[borda].set_visible(False)
        eixo.spines["bottom"].set_color("#b8c5d5")

    figura.text(0.053, 0.116,
                "Fontes: divulgações do 3T26 dos três bancos. Taxas arredondadas para uma casa decimal.",
                color="#43536a", fontsize=9)
    figura.text(0.053, 0.067,
                "Cada painel usa uma escala própria a partir de zero. Escopos e ajustes estão documentados no estudo.",
                color="#43536a", fontsize=9)
    figura.savefig(caminho, dpi=170, facecolor=figura.get_facecolor())


def main():
    indicadores = ler_indicadores(PASTA / "dados" / "indicadores.csv")
    linhas = calcular_comparativo(indicadores)
    saida = PASTA / "resultados"
    saida.mkdir(exist_ok=True)
    salvar_tabela(linhas, saida / "comparativo.csv")
    salvar_graficos(linhas, saida / "indicadores-3t26.png")
    for linha in linhas:
        print(
            f"{linha['banco']}: ROE/ROAE {linha['roe_3t26_pct']:.1f}% | "
            f"carteira {linha['crescimento_carteira_anual_pct']:+.1f}% a/a | "
            f"inadimplência {linha['inadimplencia_90d_3t26_pct']:.1f}%"
        )
    print(f"Arquivos gerados em {saida}")


if __name__ == "__main__":
    main()
