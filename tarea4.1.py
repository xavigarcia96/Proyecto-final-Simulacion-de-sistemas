import math

# ==============================================================================
# GENERADOR BASE U(0,1) - CONGRUENCIAL MIXTO (Unidad 3)
# ==============================================================================
class GeneradorUniforme:
    def __init__(self, semilla=42, a=1664525, c=1013904223, m=2**32):
        self.x = semilla
        self.a = a
        self.c = c
        self.m = m

    def siguiente(self):
        self.x = (self.a * self.x + self.c) % self.m
        return self.x / self.m


# ==============================================================================
# EJERCICIO 1: MÉTODO DE LA TRANSFORMACIÓN INVERSA (Distribución Exponencial)
# ==============================================================================
def ejercicio_1_transformada_inversa(gen, n=100, media=5.0):
    """
    Genera 'n' tiempos de servicio exponenciales con media = 5 minutos
    usando X = -media * ln(1 - U_i).
    """
    tiempos_servicio = []
    for _ in range(n):
        u_i = gen.siguiente()
        # Evitar log(0) en el caso extremo de u_i == 1.0
        while u_i >= 1.0 or u_i <= 0.0:
            u_i = gen.siguiente()
        x_i = -media * math.log(1.0 - u_i)
        tiempos_servicio.append(x_i)

    media_muestral = sum(tiempos_servicio) / n
    print("=" * 65)
    print("1. MÉTODO DE LA TRANSFORMACIÓN INVERSA (Exponencial, mu = 5 min)")
    print("=" * 65)
    print(f"Fórmula analítica: X = -5 * ln(1 - U_i)")
    print(f"Total de valores generados: {n}")
    print(f"Primeros 10 tiempos (min): {[round(x, 4) for x in tiempos_servicio[:10]]}")
    print(f"Media teórica: {media:.4f} min | Media muestral obtenida: {media_muestral:.4f} min\n")
    return tiempos_servicio


# ==============================================================================
# EJERCICIO 2: MÉTODO DE RECHAZO (Distribución Triangular en [0, 1])
# ==============================================================================
def ejercicio_2_metodo_rechazo(gen, n_aceptados=100, moda_c=0.5):
    """
    Genera valores de una Distribución Triangular en [0, 1] con moda c = 0.5.
    Función de densidad f(x):
      - Para 0 <= x <= c: f(x) = 2x / c
      - Para c <  x <= 1: f(x) = 2(1 - x) / (1 - c)
    Cota superior M = max(f(x)) = 2.0 (en x = c).
    """
    def f_triangular(x):
        if 0 <= x <= moda_c:
            return (2.0 * x) / moda_c
        elif moda_c < x <= 1.0:
            return (2.0 * (1.0 - x)) / (1.0 - moda_c)
        return 0.0

    M = 2.0  # Valor máximo de la densidad triangular en [0, 1]
    aceptados = []
    intentos_totales = 0

    while len(aceptados) < n_aceptados:
        intentos_totales += 1
        u1 = gen.siguiente()  # Candidato x en [0, 1]
        u2 = gen.siguiente()  # Altura uniforme en [0, 1]

        # Condición de aceptación: u2 <= f(u1) / M
        if u2 <= (f_triangular(u1) / M):
            aceptados.append(u1)

    rechazados = intentos_totales - len(aceptados)
    eficiencia = (len(aceptados) / intentos_totales) * 100

    print("=" * 65)
    print("2. MÉTODO DE RECHAZO (Distribución Triangular en [0, 1], c=0.5)")
    print("=" * 65)
    print(f"Valores aceptados:   {len(aceptados)}")
    print(f"Valores rechazados:  {rechazados}")
    print(f"Intentos totales:    {intentos_totales}")
    print(f"Tasa de eficiencia:  {eficiencia:.2f}% (Teórica esperada: 50.00%)")
    print(f"Primeros 10 valores: {[round(x, 4) for x in aceptados[:10]]}\n")
    return aceptados


# ==============================================================================
# EJERCICIO 3: MÉTODO DE COMPOSICIÓN (Mezcla de 2 distribuciones)
# ==============================================================================
def ejercicio_3_metodo_composicion(gen, n=100, prob_dist1=0.70):
    """
    Simula una variable compuesta (ej. tiempo de atención en caja):
      - Con probabilidad p1 = 0.70 (cliente compra rápida): Exponencial con media = 2 min
      - Con probabilidad p2 = 0.30 (cliente despensa grande): Uniforme en [6, 12] min
    """
    valores_compuestos = []
    conteo_d1 = 0
    conteo_d2 = 0

    for _ in range(n):
        u_selector = gen.siguiente()  # Selecciona qué sub-distribución usar
        u_valor = gen.siguiente()     # Genera el valor de dicha distribución

        if u_selector < prob_dist1:
            # Distribución 1: Exponencial (media = 2.0 min)
            x = -2.0 * math.log(1.0 - u_valor)
            conteo_d1 += 1
        else:
            # Distribución 2: Uniforme continua U(6, 12) -> a + (b - a) * U
            x = 6.0 + (12.0 - 6.0) * u_valor
            conteo_d2 += 1

        valores_compuestos.append(x)

    print("=" * 65)
    print("3. MÉTODO DE COMPOSICIÓN (Mezcla de 2 Distribuciones)")
    print("=" * 65)
    print(f"Sub-distribución 1 (p={prob_dist1:.2f}, Exp media=2): {conteo_d1} veces ({conteo_d1/n*100:.1f}%)")
    print(f"Sub-distribución 2 (p={1-prob_dist1:.2f}, Unif [6,12]): {conteo_d2} veces ({conteo_d2/n*100:.1f}%)")
    print(f"Media global generada: {sum(valores_compuestos)/n:.4f} min")
    print(f"Primeros 10 valores:   {[round(x, 4) for x in valores_compuestos[:10]]}\n")
    return valores_compuestos


# ==============================================================================
# EJECUCIÓN PRINCIPAL
# ==============================================================================
if __name__ == "__main__":
    generador = GeneradorUniforme(semilla=12345)

    ejercicio_1_transformada_inversa(generador, n=100, media=5.0)
    ejercicio_2_metodo_rechazo(generador, n_aceptados=100, moda_c=0.5)
    ejercicio_3_metodo_composicion(generador, n=100, prob_dist1=0.70)