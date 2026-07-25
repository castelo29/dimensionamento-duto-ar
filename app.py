# app.py
# Interface gráfica — usa as funções do engine.py e solver.py

import streamlit as st
from engine import calcular_duto, calcular_diametro_equivalente_retangular
from solver import resolver_diametro, resolver_vazao, resolver_lado_retangular
from graficos import grafico_dp_vs_diametro, grafico_velocidade_vs_diametro, grafico_comparativo_vazoes

st.set_page_config(page_title="Dimensionamento de Duto de Ar", page_icon="🌬️")

st.title("🌬️ Dimensionamento de Duto de Ar")
st.caption("Baseado na metodologia ABRAVA — Masterplan Engenheiros Associados")

aba_calcular, aba_diametro, aba_vazao, aba_retangular, aba_grafico = st.tabs(
    ["Calcular ΔP", "Achar Diâmetro", "Achar Vazão", "Duto Retangular", "📈 Gráfico"]
)

# ------------------------------------------------------------------
# ABA 1 — Calcular ΔP (cálculo direto)
# ------------------------------------------------------------------
with aba_calcular:
    st.header("Dados de entrada")

    col1, col2 = st.columns(2)
    with col1:
        vazao = st.number_input("Vazão (m³/h)", min_value=0.0, value=500.0, step=10.0, key="v1")
        diametro_mm = st.number_input("Diâmetro (mm)", min_value=0.0, value=200.0, step=10.0, key="d1")
    with col2:
        temperatura_c = st.number_input("Temperatura (°C)", value=20.0, step=1.0, key="t1")
        altitude_m = st.number_input("Altitude (m)", value=0.0, step=10.0, key="a1")

    rugosidade = st.number_input(
        "Rugosidade específica (m)", min_value=0.0, value=9e-05, step=1e-05, format="%.5f", key="r1"
    )

    if st.button("Calcular", type="primary", key="btn1"):
        resultado = calcular_duto(
            vazao=vazao,
            diametro_mm=diametro_mm,
            temperatura_c=temperatura_c,
            altitude_m=altitude_m,
            rugosidade=rugosidade,
        )

        st.header("Resultados")

        col1, col2, col3 = st.columns(3)
        col1.metric("Velocidade", f"{resultado['velocidade']:.2f} m/s")
        col2.metric("Reynolds", f"{resultado['reynolds']:.0f}")
        col3.metric("Fator de atrito (f)", f"{resultado['fator_atrito']:.5f}")

        col4, col5 = st.columns(2)
        col4.metric("Perda de carga unitária", f"{resultado['perda_carga_unitaria']:.3f} Pa/m")
        col5.metric("Regime de escoamento", resultado["regime"])

        with st.expander("Ver todos os valores calculados"):
            st.json(resultado)

# ------------------------------------------------------------------
# ABA 2 — Achar Diâmetro (dado ΔP alvo e vazão)
# ------------------------------------------------------------------
with aba_diametro:
    st.header("Dados de entrada")
    st.caption("Informe a vazão e a perda de carga máxima aceitável — o programa encontra o diâmetro necessário.")

    col1, col2 = st.columns(2)
    with col1:
        vazao2 = st.number_input("Vazão (m³/h)", min_value=0.1, value=500.0, step=10.0, key="v2")
        dp_alvo2 = st.number_input("ΔP máximo aceitável (Pa/m)", min_value=0.01, value=1.28, step=0.1, key="dp2")
    with col2:
        temperatura_c2 = st.number_input("Temperatura (°C)", value=20.0, step=1.0, key="t2")
        altitude_m2 = st.number_input("Altitude (m)", value=0.0, step=10.0, key="a2")

    rugosidade2 = st.number_input(
        "Rugosidade específica (m)", min_value=0.0, value=9e-05, step=1e-05, format="%.5f", key="r2"
    )

    if st.button("Calcular diâmetro", type="primary", key="btn2"):
        resultado2 = resolver_diametro(
            vazao=vazao2,
            dp_alvo=dp_alvo2,
            temperatura_c=temperatura_c2,
            altitude_m=altitude_m2,
            rugosidade=rugosidade2,
        )

        st.header("Resultado")
        st.metric("Diâmetro necessário", f"{resultado2['diametro_mm']:.1f} mm")

        col1, col2, col3 = st.columns(3)
        col1.metric("Velocidade", f"{resultado2['velocidade']:.2f} m/s")
        col2.metric("Reynolds", f"{resultado2['reynolds']:.0f}")
        col3.metric("Regime", resultado2["regime"])

        with st.expander("Ver todos os valores calculados"):
            st.json(resultado2)

# ------------------------------------------------------------------
# ABA 3 — Achar Vazão (dado ΔP alvo e diâmetro)
# ------------------------------------------------------------------
with aba_vazao:
    st.header("Dados de entrada")
    st.caption("Informe o diâmetro do duto e a perda de carga máxima aceitável — o programa encontra a vazão máxima.")

    col1, col2 = st.columns(2)
    with col1:
        diametro3 = st.number_input("Diâmetro (mm)", min_value=1.0, value=200.0, step=10.0, key="d3")
        dp_alvo3 = st.number_input("ΔP máximo aceitável (Pa/m)", min_value=0.01, value=1.28, step=0.1, key="dp3")
    with col2:
        temperatura_c3 = st.number_input("Temperatura (°C)", value=20.0, step=1.0, key="t3")
        altitude_m3 = st.number_input("Altitude (m)", value=0.0, step=10.0, key="a3")

    rugosidade3 = st.number_input(
        "Rugosidade específica (m)", min_value=0.0, value=9e-05, step=1e-05, format="%.5f", key="r3"
    )

    if st.button("Calcular vazão", type="primary", key="btn3"):
        resultado3 = resolver_vazao(
            diametro_mm=diametro3,
            dp_alvo=dp_alvo3,
            temperatura_c=temperatura_c3,
            altitude_m=altitude_m3,
            rugosidade=rugosidade3,
        )

        st.header("Resultado")
        st.metric("Vazão máxima", f"{resultado3['vazao']:.1f} m³/h")

        col1, col2, col3 = st.columns(3)
        col1.metric("Velocidade", f"{resultado3['velocidade']:.2f} m/s")
        col2.metric("Reynolds", f"{resultado3['reynolds']:.0f}")
        col3.metric("Regime", resultado3["regime"])

        with st.expander("Ver todos os valores calculados"):
            st.json(resultado3)

# ------------------------------------------------------------------
# ABA 4 — Duto Retangular (converter diâmetro equivalente em a x b)
# ------------------------------------------------------------------
with aba_retangular:
    st.header("Converter diâmetro equivalente em duto retangular")
    st.caption("Informe o diâmetro equivalente desejado e uma dimensão fixa (b) — o programa calcula a outra (a).")

    diametro_eq4 = st.number_input(
        "Diâmetro equivalente (mm)", min_value=1.0, value=200.0, step=10.0, key="deq4"
    )
    b4 = st.number_input("Dimensão fixa — b (mm)", min_value=1.0, value=150.0, step=10.0, key="b4")

    if st.button("Calcular dimensão", type="primary", key="btn4"):
        a4 = resolver_lado_retangular(b_mm=b4, diametro_eq_alvo_mm=diametro_eq4)
        conferencia4 = calcular_diametro_equivalente_retangular(a4, b4)

        st.header("Resultado")
        col1, col2 = st.columns(2)
        col1.metric("Dimensão necessária — a", f"{a4:.1f} mm")
        col2.metric("Diâmetro equivalente do duto a×b", f"{conferencia4:.1f} mm")

        st.caption(f"Duto final: {a4:.0f} mm × {b4:.0f} mm")

        # ------------------------------------------------------------------

# ABA 5 — Gráfico
with aba_grafico:
    st.header("Curvas de dimensionamento")
    st.caption("Veja como o ΔP e a velocidade variam conforme o diâmetro, para uma vazão fixa.")
    
    tipo_grafico = st.radio(
    "Escolha o gráfico:", ["Perda de carga (ΔP)", "Velocidade", "Comparar vazões"],
    horizontal=True, key="tipo_grafico",
)

    col1, col2 = st.columns(2)
    with col1:
        vazao5 = st.number_input("Vazão (m³/h)", min_value=0.1, value=500.0, step=10.0, key="v5")
        diametro_destacado5 = st.number_input(
            "Diâmetro escolhido no projeto (mm)", min_value=0.0, value=200.0, step=10.0, key="d5"
        )
    with col2:
        diametro_min5 = st.number_input("Diâmetro mínimo do gráfico (mm)", min_value=1.0, value=50.0, step=10.0, key="dmin5")
        diametro_max5 = st.number_input("Diâmetro máximo do gráfico (mm)", min_value=1.0, value=500.0, step=10.0, key="dmax5")

    diametro_destacado_final = diametro_destacado5 if diametro_destacado5 > 0 else None

if tipo_grafico == "Perda de carga (ΔP)":
        fig = grafico_dp_vs_diametro(
            vazao=vazao5,
            diametro_min_mm=diametro_min5,
            diametro_max_mm=diametro_max5,
            diametro_destacado_mm=diametro_destacado_final,
        )
        st.plotly_chart(fig, use_container_width=True)

elif tipo_grafico == "Velocidade":
        fig = grafico_velocidade_vs_diametro(
            vazao=vazao5,
            diametro_min_mm=diametro_min5,
            diametro_max_mm=diametro_max5,
            diametro_destacado_mm=diametro_destacado_final,
        )
        st.plotly_chart(fig, use_container_width=True)

else:  # Comparar vazões
        vazoes_texto = st.text_input(
            "Vazões a comparar, separadas por vírgula (m³/h)",
            value="300, 500, 800", key="vazoes_comp",
        )
        try:
            lista_vazoes = [float(v.strip()) for v in vazoes_texto.split(",") if v.strip()]
            fig = grafico_comparativo_vazoes(
                vazoes=lista_vazoes,
                diametro_min_mm=diametro_min5,
                diametro_max_mm=diametro_max5,
            )
            st.plotly_chart(fig, use_container_width=True)
        except ValueError:
            st.error("Digite números válidos separados por vírgula, ex: 300, 500, 800")