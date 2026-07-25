# dados_gerais.py
# Aqui guardamos os dados de entrada do projeto — equivalente à aba "Dados Gerais"

vazao = 5.0              # valor da vazão
unidade_vazao = "m3/h"    # "m3/h" ou "l/h"
fluido = "água"
temperatura = 20.0        # oC

peso_especifico = 1000.0  # kgf/m3
viscosidade_cinematica = 1.7765e-06  # m2/s

material_tubo = "aço"
condicao_tubo = "novos"        # "novos" ou "velhos"
rugosidade = 4.6e-05            # m

print("Vazão:", vazao, unidade_vazao)
print("Fluido:", fluido)
print("Temperatura:", temperatura, "oC")
print("Viscosidade cinemática:", viscosidade_cinematica, "m2/s")
print("Material:", material_tubo, "-", condicao_tubo)
print("Rugosidade:", rugosidade, "m")