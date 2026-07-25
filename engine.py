# engine.py
# Motor de cálculo — funções puras, reutilizáveis
# Aqui começamos com a velocidade (equivalente à célula AY10 da aba DIVERSOS)

import math

def calcular_densidade_ar(altitude_m, temperatura_c):
    """
    Densidade do ar (kg/m3), pela equação barométrica.
    Equivalente à célula B18 da aba 'Dados Gerais' da planilha.
    """
    temperatura_k = temperatura_c + 273.15
    return (101325 * (1 - 2.25577e-5 * altitude_m) ** 5.2559) / (287.055 * temperatura_k)


def calcular_viscosidade_ar(temperatura_c):
    """
    Viscosidade cinemática do ar (m2/s), pela fórmula de Sutherland,
    já convertida de viscosidade absoluta (μ) para cinemática (ν = μ/ρ).
    Equivalente à célula B19 da aba 'Dados Gerais' da planilha.
    """
    temperatura_k = temperatura_c + 273.15
    viscosidade_absoluta = 1.458e-6 * temperatura_k ** 1.5 / (temperatura_k + 110.4)  # N.s/m2 (μ)
    densidade = calcular_densidade_ar(0, temperatura_c)  # aproximação a nível do mar pra converter
    return viscosidade_absoluta / densidade  # ν = μ / ρ

def calcular_velocidade(vazao, diametro_mm, unidade_vazao="m3/h"):
    """
    Calcula a velocidade do fluido no tubo (m/s).

    vazao          -> valor da vazão
    diametro_mm    -> diâmetro interno do tubo, em mm
    unidade_vazao  -> "m3/h" ou "l/h"
    """
    if vazao == 0 or diametro_mm == 0:
        return None  # equivalente ao "" da planilha quando falta dado

    diametro_m = diametro_mm / 1000  # a fórmula do Excel converte mm -> m

    if unidade_vazao == "m3/h":
        velocidade = vazao * 4 / (3600 * math.pi * diametro_m ** 2)
    else:  # l/h
        velocidade = vazao * 4 / (1000 * math.pi * diametro_m ** 2)

    return velocidade

def calcular_reynolds(velocidade, diametro_mm, viscosidade_cinematica):
    """
    Calcula o número de Reynolds (adimensional).
    Re = v * D / viscosidade

    velocidade              -> m/s
    diametro_mm              -> mm
    viscosidade_cinematica   -> m2/s
    """
    if velocidade is None:
        return None

    diametro_m = diametro_mm / 1000
    reynolds = velocidade * diametro_m / viscosidade_cinematica
    return reynolds


def classificar_regime(reynolds, fator_atrito, rugosidade_relativa):
    """
    Classifica o regime de escoamento (versão completa, igual à planilha).
    Precisa do fator de atrito e da rugosidade relativa pra diferenciar
    as zonas de transição do diagrama de Moody.
    """
    if reynolds is None:
        return None

    if reynolds < 2000:
        return "LAMINAR"
    if reynolds < 4000:
        return "ZONA CRÍTICA"

    # o quanto o f atual se afasta da curva de tubo hidraulicamente liso
    indicador = 100 * abs(1 - (2 * math.log10(reynolds * math.sqrt(fator_atrito)) - 0.8) ** -2 / fator_atrito)
    if indicador < 1:
        return "CMD LMT LAMINAR"

    limite = round(503.1529 / rugosidade_relativa ** 1.1413)
    if limite > round(reynolds):
        return "TRANSIÇÃO CMD LMT"
    return "TOTAL TURBULENTO"

def calcular_rugosidade_relativa(rugosidade, diametro_mm):
    """
    Rugosidade relativa = rugosidade do material / diâmetro interno.
    Ambos precisam estar na mesma unidade (metros).
    """
    diametro_m = diametro_mm / 1000
    return rugosidade / diametro_m


def calcular_fator_atrito(reynolds, rugosidade_relativa):
    """
    Fator de atrito de Darcy (f), usado na equação de Darcy-Weisbach.

    - Regime laminar (Re < 2000): fórmula direta f = 64/Re
    - Regime turbulento: equação de Colebrook-White, resolvida por
      aproximações sucessivas (a planilha faz isso "na unha" repetindo
      a fórmula 8 vezes; aqui fazemos com um loop)
    """
    if reynolds is None or reynolds == 0:
        return None

    if reynolds < 2000:
        return 64 / reynolds

    rr = rugosidade_relativa
    x = 1.74 - 2 * math.log10(2 * rr)          # 1ª aproximação (nível mais interno da planilha)
    for _ in range(7):                          # mais 7 repetições = 8 níveis, igual à planilha
        x = 1.74 - 2 * math.log10(2 * rr + x * 18.7 / reynolds)

    fator_atrito = x ** -2
    return fator_atrito

def calcular_perda_carga_unitaria(fator_atrito, densidade, velocidade, diametro_mm):
    """
    Calcula a perda de carga por metro de duto (Pa/m).
    ΔP/m = f * ρ * v² / (2 * D)

    fator_atrito   -> adimensional
    densidade      -> kg/m3
    velocidade     -> m/s
    diametro_mm    -> mm
    """
    if fator_atrito is None:
        return None

    diametro_m = diametro_mm / 1000
    return fator_atrito * densidade * velocidade ** 2 / (2 * diametro_m)

def calcular_duto(vazao, diametro_mm, temperatura_c=20.0, altitude_m=0.0,
                   rugosidade=9e-05, unidade_vazao="m3/h"):
    densidade = calcular_densidade_ar(altitude_m, temperatura_c)
    viscosidade = calcular_viscosidade_ar(temperatura_c)

    v = calcular_velocidade(vazao, diametro_mm, unidade_vazao)
    re = calcular_reynolds(v, diametro_mm, viscosidade)
    rr = calcular_rugosidade_relativa(rugosidade, diametro_mm)
    f = calcular_fator_atrito(re, rr)
    regime = classificar_regime(re, f, rr)          # <- agora depois do f
    dp = calcular_perda_carga_unitaria(f, densidade, v, diametro_mm)

    return {
        "densidade": densidade,
        "viscosidade": viscosidade,
        "velocidade": v,
        "reynolds": re,
        "regime": regime,
        "rugosidade_relativa": rr,
        "fator_atrito": f,
        "perda_carga_unitaria": dp,
    }

def calcular_diametro_equivalente_retangular(a_mm, b_mm):
    """
    Diâmetro circular equivalente de um duto retangular a x b,
    pela equação de Huebscher (ASHRAE) — igual à célula C6 do
    SOLVER 'a = f(b, Øeq)' da planilha.
    """
    if a_mm == 0 or b_mm == 0:
        return None
    return 1.3 * (a_mm * b_mm) ** 0.625 / (a_mm + b_mm) ** 0.25

if __name__ == "__main__":
    resultado = calcular_duto(
        vazao=500.0,
        diametro_mm=200.0,
        temperatura_c=20.0,
        altitude_m=0.0,
        rugosidade=9e-05,
        unidade_vazao="m3/h",
    )

    for chave, valor in resultado.items():
        print(f"{chave}: {valor}")