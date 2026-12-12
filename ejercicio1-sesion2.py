"""
Módulo en la simulación de sistemas de eventos discretos.
Ejercicio 1: Simulación de líneas de espera (Teoría de colas).
Descripción: Este script simula el comportamiento de una caja registradora o
ventanilla de una cafetería, calculando tiempos de espera, horas de salida y
el tiempo total que cada cliente pasa en la cola.
"""

from __future__ import annotations

try:
    import pandas as pd
except ModuleNotFoundError:
    pd = None


def simular_caja(llegadas: list, servicios: list):
    """
    Simula la atención de clientes en un servidor único.

    Parámetros:
    -----------
    Llegadas: list
        Lista de minutos de llegada de los clientes.
    Servicios: list
        Lista con la duración en minutos del servicio de cada cliente.

    Retorna:
    --------
    list[dict] | pd.DataFrame
        Tabla detallada con los tiempos de inicio, espera, salida y permanencia
        de cada cliente.
    """
    if len(llegadas) != len(servicios):
        raise ValueError("Llegadas y servicios deben tener la misma longitud.")

    t_inicio = []
    t_espera = []
    t_salida = []
    t_sistema = []

    t_caja_libre = 0

    for i in range(len(llegadas)):
        arr = llegadas[i]
        dur = servicios[i]

        inicio = max(arr, t_caja_libre)
        espera = max(0, inicio - arr)
        salida = inicio + dur
        sistema = salida - arr

        t_inicio.append(inicio)
        t_espera.append(espera)
        t_salida.append(salida)
        t_sistema.append(sistema)

        t_caja_libre = salida

    resultados = [
        {
            'Cliente': i + 1,
            'T_llegada': llegadas[i],
            'T_servicio': servicios[i],
            'T_inicio': t_inicio[i],
            'T_espera_Fila': t_espera[i],
            'T_salida': t_salida[i],
            'T_sistema': t_sistema[i],
        }
        for i in range(len(llegadas))
    ]

    if pd is not None:
        return pd.DataFrame({
            'Cliente': [r['Cliente'] for r in resultados],
            'T_llegada': [r['T_llegada'] for r in resultados],
            'T_servicio': [r['T_servicio'] for r in resultados],
            'T_inicio': [r['T_inicio'] for r in resultados],
            'T_espera_Fila': [r['T_espera_Fila'] for r in resultados],
            'T_salida': [r['T_salida'] for r in resultados],
            'T_sistema': [r['T_sistema'] for r in resultados],
        })

    return resultados


if __name__ == "__main__":
    tiempos_llegada = [0, 2, 4, 5, 7]
    tiempos_servicio = [3, 2, 1, 4, 2]

    df_resultados = simular_caja(tiempos_llegada, tiempos_servicio)

    print("=== Resultados de la simulación de colas ===")
    if pd is not None:
        print(df_resultados.to_string(index=False))
    else:
        for fila in df_resultados:
            print(fila)

    if pd is not None:
        promedio_espera = df_resultados['T_espera_Fila'].mean()
        promedio_sistema = df_resultados['T_sistema'].mean()
    else:
        promedio_espera = sum(fila['T_espera_Fila'] for fila in df_resultados) / len(df_resultados)
        promedio_sistema = sum(fila['T_sistema'] for fila in df_resultados) / len(df_resultados)

    print("\n=== Resumen de indicadores de desempeño ===")
    print(f"Tiempo promedio de espera en fila: {promedio_espera:.2f} minutos")
    print(f"Tiempo promedio en el sistema (espera + servicio): {promedio_sistema:.2f} minutos")
