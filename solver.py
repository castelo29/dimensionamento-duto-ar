# solver.py
# Funções que resolvem os problemas "de trás pra frente" da planilha,
# usando busca numérica (equivalente ao Atingir Meta do Excel)

from scipy.optimize import brentq
from engine import calcular_duto, calcular_diametro_equivalente_retangular


def resolver_diametro(vazao, dp_alvo, temperatura_c=20.0, altitude_m=0.0,
                       rugosidade=9e-05, unidade_vazao="m3/h",
                       diametro_min_mm=10.0, diametro_max_mm=3000.0):
    """
    Encontra o diâmetro (mm) que resulta na perda de carga unitária
    desejada (dp_alvo, em Pa/m), para uma dada vazão.

    Equivalente ao SOLVER 'Øeq, v = f(ΔPunit, Q)' da planilha.
    """

    def diferenca(diametro_mm):
        # Quanto a perda de carga calculada se afasta da desejada.
        # Quando essa função retorna 0, achamos o diâmetro certo.
        resultado = calcular_duto(
            vazao=vazao, diametro_mm=diametro_mm,
            temperatura_c=temperatura_c, altitude_m=altitude_m,
            rugosidade=rugosidade, unidade_vazao=unidade_vazao,
        )
        return resultado["perda_carga_unitaria"] - dp_alvo

    diametro_encontrado = brentq(diferenca, diametro_min_mm, diametro_max_mm)

    # Já aproveita e devolve o cálculo completo pra esse diâmetro
    resultado_final = calcular_duto(
        vazao=vazao, diametro_mm=diametro_encontrado,
        temperatura_c=temperatura_c, altitude_m=altitude_m,
        rugosidade=rugosidade, unidade_vazao=unidade_vazao,
    )
    resultado_final["diametro_mm"] = diametro_encontrado
    return resultado_final

def resolver_vazao(diametro_mm, dp_alvo, temperatura_c=20.0, altitude_m=0.0,
                    rugosidade=9e-05, unidade_vazao="m3/h",
                    vazao_min=0.1, vazao_max=100000.0):
    """
    Encontra a vazão que resulta na perda de carga unitária desejada
    (dp_alvo, em Pa/m), para um diâmetro já definido.

    Equivalente ao SOLVER 'Q = f(ΔPunit, Øe)' da planilha.
    """

    def diferenca(vazao):
        resultado = calcular_duto(
            vazao=vazao, diametro_mm=diametro_mm,
            temperatura_c=temperatura_c, altitude_m=altitude_m,
            rugosidade=rugosidade, unidade_vazao=unidade_vazao,
        )
        return resultado["perda_carga_unitaria"] - dp_alvo

    vazao_encontrada = brentq(diferenca, vazao_min, vazao_max)

    resultado_final = calcular_duto(
        vazao=vazao_encontrada, diametro_mm=diametro_mm,
        temperatura_c=temperatura_c, altitude_m=altitude_m,
        rugosidade=rugosidade, unidade_vazao=unidade_vazao,
    )
    resultado_final["vazao"] = vazao_encontrada
    return resultado_final

def resolver_lado_retangular(b_mm, diametro_eq_alvo_mm, a_min_mm=10.0, a_max_mm=5000.0):
    """
    Encontra a dimensão 'a' de um duto retangular a x b que resulta
    no diâmetro equivalente desejado, dada a dimensão 'b' (fixa).

    Equivalente ao SOLVER 'a = f(b, Øeq)' da planilha.
    """

    def diferenca(a_mm):
        return calcular_diametro_equivalente_retangular(a_mm, b_mm) - diametro_eq_alvo_mm

    return brentq(diferenca, a_min_mm, a_max_mm)

if __name__ == "__main__":
    # Passo 1: acho o diâmetro circular ideal pra vazão e ΔP do projeto
    resultado1 = resolver_diametro(vazao=500.0, dp_alvo=1.2838)
    print("--- Passo 1: diâmetro circular ideal ---")
    print(f"Øequivalente: {resultado1['diametro_mm']:.2f} mm")

    print()

    # Passo 2: só tenho 150mm de altura disponível no forro (b fixo) —
    # qual largura (a) o duto precisa ter pra manter o mesmo desempenho?
    b_fixo = 150.0
    a_necessario = resolver_lado_retangular(
        b_mm=b_fixo, diametro_eq_alvo_mm=resultado1['diametro_mm']
    )
    print("--- Passo 2: conversão para duto retangular ---")
    print(f"Com b = {b_fixo:.0f} mm (altura disponível), a = {a_necessario:.2f} mm (largura necessária)")

    # Conferindo: o duto a x b encontrado deve devolver o mesmo Øeq
    from engine import calcular_diametro_equivalente_retangular
    conferencia = calcular_diametro_equivalente_retangular(a_necessario, b_fixo)
    print(f"Conferência — Øeq do duto {a_necessario:.0f}x{b_fixo:.0f}mm: {conferencia:.2f} mm")