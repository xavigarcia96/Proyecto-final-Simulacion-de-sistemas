"""
Modulo Generacion de Numeros Pseudoaleatorios
Ejercicio 2: Algoritmo congruencial mixto (lineal)
Formula xn+1 = (a * xn + c) mod m
    rn = xn / m
Descripcion: Genera numeros pseudoaleatorios uniformemente distribuidos en el intervalo [0, 1) usando el algoritmo congruencial mixto.
"""

import pandas as pd


def generador_congruencia_mixto(x0: int, a: int, c: int, m: int) -> pd.DataFrame:
    """
    Genera una secuencia de numeros pseudoaleatorios usando el metodo congruencial mixto.
    x0: semilla inicial (entero)
    a: multiplicador (entero)
    c: incremento (entero)
    m: modulo (entero)

    Retorna:
        pd.DataFrame con los valores Xn y los pseudoaleatorios rn generados.
    """
    if m <= 0:
        raise ValueError("El modulo m debe ser mayor que 0.")

    xi = x0
    historial = []

    # El periodo maximo posible de este generador es m.
    for i in range(m):
        xi_siguiente = (a * xi + c) % m
        ri = xi_siguiente / m

        historial.append({
            'Iteracion': i + 1,
            'X_i': xi_siguiente,
            'r_i': ri,
        })

        xi = xi_siguiente

        # Si se repite la semilla inicial, el generador entra en un ciclo.
        if xi == x0:
            break

    return pd.DataFrame(historial)


if __name__ == "__main__":
    semilla = 4
    multiplicador = 5
    constante_c = 7
    modulo = 8

    print(f"Generador secuencia con X0={semilla}, a={multiplicador}, c={constante_c}, m={modulo}\n")
    df_numeros = generador_congruencia_mixto(semilla, multiplicador, constante_c, modulo)

    print(df_numeros.to_string(index=False))
    print(f"\nPeriodo alcanzado: {len(df_numeros)} numeros generados antes de repetirse.")
