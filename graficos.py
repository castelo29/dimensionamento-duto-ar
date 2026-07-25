# graficos.py
# Funções que geram gráficos a partir dos cálculos do engine.py

import plotly.graph_objects as go
from engine import calcular_duto


def grafico_dp_vs_diametro(vazao, temperatura_c=20.0, altitude_m=0.0,
                            rugosidade=9e-05, diametro_min_mm=50.0,
                            diametro_max_mm=500.0, diametro_destacado_mm=None):
    """
    Gera um gráfico de linha mostrando como a perda de carga unitária (Pa/m)
    varia conforme o diâmetro do duto, para uma vazão fixa.

    diametro_destacado_mm -> se informado, marca esse ponto específico no gráfico
    (ex: o diâmetro que você escolheu no projeto)
    """

    # Gera 60 diâmetros igualmente espaçados entre o mínimo e o máximo
    diametros = [diametro_min_mm + i * (diametro_max_mm - diametro_min_mm) / 59 for i in range(60)]

    perdas_carga = []
    for d in diametros:
        resultado = calcular_duto(
            vazao=vazao, diametro_mm=d, temperatura_c=temperatura_c,
            altitude_m=altitude_m, rugosidade=rugosidade,
        )
        perdas_carga.append(resultado["perda_carga_unitaria"])

    fig = go.Figure()

    # A curva principal
    fig.add_trace(go.Scatter(
        x=diametros, y=perdas_carga,
        mode="lines", name="ΔP unitário",
        line=dict(color="#1f77b4", width=3),
    ))

    # Se um diâmetro foi escolhido, marca ele com um ponto destacado
    if diametro_destacado_mm is not None:
        resultado_destacado = calcular_duto(
            vazao=vazao, diametro_mm=diametro_destacado_mm, temperatura_c=temperatura_c,
            altitude_m=altitude_m, rugosidade=rugosidade,
        )
        fig.add_trace(go.Scatter(
            x=[diametro_destacado_mm], y=[resultado_destacado["perda_carga_unitaria"]],
            mode="markers", name="Diâmetro escolhido",
            marker=dict(color="red", size=14, symbol="star"),
        ))

    fig.update_layout(
        title=f"Perda de carga vs. Diâmetro — Vazão de {vazao:.0f} m³/h",
        xaxis_title="Diâmetro (mm)",
        yaxis_title="Perda de carga unitária (Pa/m)",
        hovermode="x unified",
    )

    return fig

def grafico_velocidade_vs_diametro(vazao, temperatura_c=20.0, altitude_m=0.0,
                                     unidade_vazao="m3/h", diametro_min_mm=50.0,
                                     diametro_max_mm=500.0, diametro_destacado_mm=None):
    """
    Gera um gráfico de linha mostrando como a velocidade do ar varia
    conforme o diâmetro do duto, para uma vazão fixa. Inclui uma faixa
    de referência (4 a 8 m/s) — velocidades usuais de projeto para
    evitar ruído excessivo.
    """
    diametros = [diametro_min_mm + i * (diametro_max_mm - diametro_min_mm) / 59 for i in range(60)]

    velocidades = []
    for d in diametros:
        resultado = calcular_duto(
            vazao=vazao, diametro_mm=d, temperatura_c=temperatura_c,
            altitude_m=altitude_m, unidade_vazao=unidade_vazao,
        )
        velocidades.append(resultado["velocidade"])

    fig = go.Figure()

    # Faixa de referência (sombreada), só como orientação visual
    fig.add_hrect(
        y0=4, y1=8, fillcolor="green", opacity=0.08, line_width=0,
        annotation_text="faixa usual de projeto (referência)", annotation_position="top left",
    )

    fig.add_trace(go.Scatter(
        x=diametros, y=velocidades,
        mode="lines", name="Velocidade",
        line=dict(color="#ff7f0e", width=3),
    ))

    if diametro_destacado_mm is not None:
        resultado_destacado = calcular_duto(
            vazao=vazao, diametro_mm=diametro_destacado_mm, temperatura_c=temperatura_c,
            altitude_m=altitude_m, unidade_vazao=unidade_vazao,
        )
        fig.add_trace(go.Scatter(
            x=[diametro_destacado_mm], y=[resultado_destacado["velocidade"]],
            mode="markers", name="Diâmetro escolhido",
            marker=dict(color="red", size=14, symbol="star"),
        ))

    fig.update_layout(
        title=f"Velocidade vs. Diâmetro — Vazão de {vazao:.0f} m³/h",
        xaxis_title="Diâmetro (mm)",
        yaxis_title="Velocidade (m/s)",
        hovermode="x unified",
    )

    return fig

def grafico_comparativo_vazoes(vazoes, temperatura_c=20.0, altitude_m=0.0,
                                 rugosidade=9e-05, diametro_min_mm=50.0,
                                 diametro_max_mm=500.0):
    """
    Compara a curva de perda de carga de várias vazões diferentes,
    todas no mesmo gráfico — útil pra comparar cenários de projeto.

    vazoes -> lista de valores de vazão (m3/h), ex: [300, 500, 800]
    """
    diametros = [diametro_min_mm + i * (diametro_max_mm - diametro_min_mm) / 59 for i in range(60)]

    fig = go.Figure()

    cores = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]

    for i, vazao in enumerate(vazoes):
        perdas_carga = []
        for d in diametros:
            resultado = calcular_duto(
                vazao=vazao, diametro_mm=d, temperatura_c=temperatura_c,
                altitude_m=altitude_m, rugosidade=rugosidade,
            )
            perdas_carga.append(resultado["perda_carga_unitaria"])

        cor = cores[i % len(cores)]  # repete as cores se tiver mais de 5 vazões
        fig.add_trace(go.Scatter(
            x=diametros, y=perdas_carga,
            mode="lines", name=f"{vazao:.0f} m³/h",
            line=dict(color=cor, width=3),
        ))

    fig.update_layout(
        title="Comparativo de perda de carga — múltiplas vazões",
        xaxis_title="Diâmetro (mm)",
        yaxis_title="Perda de carga unitária (Pa/m)",
        hovermode="x unified",
    )

    return fig