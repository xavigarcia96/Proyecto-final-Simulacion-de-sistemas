"""
Prueba estadística de los promedios para números pseudoaleatorios.

Ejercicio 3: prueba de uniformidad.
"""

import math
from statistics import NormalDist


def prueba_promedio(R: list, alpha: float = 0.05) -> dict:
    """
    Realiza la prueba de los promedios (prueba Z) para verificar uniformidad.

    R debe contener números pseudoaleatorios en el intervalo [0, 1].
    El nivel de significancia predeterminado es 0.05.
    """
    if not R:
        raise ValueError("La lista R no puede estar vacía.")

    if not all(isinstance(valor, (int, float)) and math.isfinite(valor)
               and 0 <= valor <= 1 for valor in R):
        raise ValueError("Los datos deben ser números finitos en el intervalo [0, 1].")

    if not 0 < alpha < 1:
        raise ValueError("Alpha debe estar entre 0 y 1.")

    n = len(R)
    r_bar = sum(R) / n
    error_estandar = 1 / math.sqrt(12 * n)
    z0 = (r_bar - 0.5) / error_estandar
    z_critico = NormalDist().inv_cdf(1 - alpha / 2)
    pasa_prueba = abs(z0) < z_critico

    return {
        "n": n,
        "Media_muestral": r_bar,
        "error_estandar": error_estandar,
        "Estadistico_Z0": z0,
        "Valor_critico_z": z_critico,
        "pasa_prueba": pasa_prueba,
    }


if __name__ == "__main__":
    datos_r = [0.1, 0.4, 0.6, 0.8, 0.3, 0.5, 0.9, 0.2, 0.7, 0.05]
    res = prueba_promedio(datos_r, alpha=0.05)

    print("Prueba de promedios - Uniformidad:")
    print(f"Cantidad de datos (n): {res['n']}")
    print(f"Media observada (r_bar): {res['Media_muestral']:.4f}")
    print(f"Estadístico Z0: {res['Estadistico_Z0']:.4f}")
    print(f"Valor crítico z: {res['Valor_critico_z']:.4f}")
    print("----------------------------")
    if res["pasa_prueba"]:
        print("DICTAMEN APROBADO: La media de la muestra es estadísticamente igual a 0.5 (nivel de confianza del 95%)")
    else:
        print("DICTAMEN RECHAZADO: La media de la muestra no es estadísticamente igual a 0.5 (nivel de confianza del 95%)")

