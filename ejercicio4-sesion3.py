"""
Realiza la prueba de poker para numeros pseudoaleatorios de 3 digitos.

R_floats debe contener numeros pseudoaleatorios en el intervalo [0, 1].
El nivel de significancia predeterminado es 0.05.
"""

import math
from decimal import Decimal


def prueba_poker_3_digitos(R_floats: list, alpha: float = 0.05) -> dict:
    """
    Ejecuta la prueba del poker analizando los primeros 3 decimales de cada numero.

    Clasifica cada numero como todos diferentes (TD), un par (1P) o tercia (T).
    """
    if not R_floats:
        raise ValueError("La lista R_floats no puede estar vacia.")

    if not all(
        isinstance(valor, (int, float))
        and not isinstance(valor, bool)
        and math.isfinite(valor)
        and 0 <= valor <= 1
        for valor in R_floats
    ):
        raise ValueError("Los datos deben ser numeros finitos en el intervalo [0, 1].")

    if not isinstance(alpha, (int, float)) or isinstance(alpha, bool):
        raise ValueError("Alpha debe ser un numero entre 0 y 1.")

    if not math.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("Alpha debe estar entre 0 y 1.")

    todos_diferentes = 0
    un_par = 0
    tercia = 0

    for valor in R_floats:
        tres_decimales = int(Decimal(str(valor)) * 1000) % 1000
        digitos = f"{tres_decimales:03d}"
        digitos_unicos = len(set(digitos))

        if digitos_unicos == 3:
            todos_diferentes += 1
        elif digitos_unicos == 2:
            un_par += 1
        else:
            tercia += 1

    observados = [
        todos_diferentes,
        un_par,
        tercia,
    ]
    probabilidades = [0.720, 0.270, 0.010]

    n = len(R_floats)
    esperados = [n * probabilidad for probabilidad in probabilidades]

    chi_cuadrado = sum(
        (observado - esperado) ** 2 / esperado
        for observado, esperado in zip(observados, esperados)
    )

    grados_libertad = len(probabilidades) - 1
    # Para 2 grados de libertad, P(X^2 > x) = exp(-x / 2).
    chi_critico = -2 * math.log(alpha)
    pasa_prueba = chi_cuadrado < chi_critico

    return {
        "n": n,
        "grados_libertad": grados_libertad,
        "Observados_TD_1p_Tercia": observados,
        "Esperados_TD_1p_Tercia": esperados,
        "Chi_Cuadrado": chi_cuadrado,
        "Chi_Critico": chi_critico,
        "pasa_prueba": pasa_prueba,
    }


if __name__ == "__main__":
    datos_poker = [0.375, 0.775, 0.625, 0.888, 0.125]
    res = prueba_poker_3_digitos(datos_poker, alpha=0.05)

    print("Prueba de Poker - 3 digitos:")
    print(
        "Frecuencias observadas (TD, 1P, Tercia): "
        f"{res['Observados_TD_1p_Tercia']}"
    )
    print(
        "Frecuencias esperadas (TD, 1P, Tercia): "
        f"{res['Esperados_TD_1p_Tercia']}"
    )
    print(f"Estadistico Chi-cuadrado: {res['Chi_Cuadrado']:.4f}")
    print(f"Valor critico Chi-cuadrado: {res['Chi_Critico']:.4f}")
    print("----------------------------")

    if res["pasa_prueba"]:
        print(
            "DICTAMEN APROBADO: Los datos siguen la distribucion uniforme "
            "(nivel de confianza del 95%)"
        )
    else:
        print(
            "DICTAMEN RECHAZADO: Los datos no siguen la distribucion uniforme "
            "(nivel de confianza del 95%)"
        )
