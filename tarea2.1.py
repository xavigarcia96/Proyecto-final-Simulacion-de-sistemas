def generador_congruencial_mixto(x0, a, c, m, n_numeros):
    """
    Implementa X_{i+1} = (a * X_i + c) mod m
    Retorna la lista de iteraciones y el periodo de la secuencia.
    """
    resultados = []
    vistos = {}  # Guarda valor_X: indice para detectar el periodo exacto
    periodo = None

    x_actual = x0
    vistos[x_actual] = 0

    # Iteramos lo suficiente para generar los numeros y asegurar encontrar el periodo
    max_iter = max(n_numeros, m + 1)

    for i in range(1, max_iter + 1):
        x_siguiente = (a * x_actual + c) % m
        u_i = x_siguiente / m  # Normalización U_i  U(0, 1)

        if i <= n_numeros:
            resultados.append((i, x_actual, x_siguiente, u_i))

        if periodo is None:
            if x_siguiente in vistos:
                periodo = i - vistos[x_siguiente]
            else:
                vistos[x_siguiente] = i

        x_actual = x_siguiente

    return resultados, periodo


def generador_congruencial_multiplicativo(x0, a, m):
    """
    Implementa X_{i+1} = (a * X_i) mod m
    Evalúa el periodo real frente al periodo máximo esperado (m / 4).
    """
    resultados = []
    vistos = {}
    periodo = None

    x_actual = x0
    vistos[x_actual] = 0

    for i in range(1, m + 1):
        x_siguiente = (a * x_actual) % m
        u_i = x_siguiente / m

        resultados.append((i, x_actual, x_siguiente, u_i))

        if x_siguiente in vistos:
            periodo = i - vistos[x_siguiente]
            break

        vistos[x_siguiente] = i
        x_actual = x_siguiente

    periodo_esperado = m / 4
    alcanza_maximo = periodo == periodo_esperado

    return resultados, periodo, periodo_esperado, alcanza_maximo


# 1. GENERADOR CONGRUENCIAL MIXTO
print("=" * 65)
print("1. GENERADOR CONGRUENCIAL MIXTO")
print("Parámetros: X0 = 27, a = 17, c = 43, m = 100")
print("=" * 65)

tabla_mixto, periodo_mixto = generador_congruencial_mixto(
    x0=27, a=17, c=43, m=100, n_numeros=50
)

print(f"{'i':<5} | {'X_i':<8} | {'X_{i+1}':<10} | {'U_i ~ U(0,1)':<12}")
print("-" * 45)
for fila in tabla_mixto:
    print(f"{fila[0]:<5} | {fila[1]:<8} | {fila[2]:<10} | {fila[3]:<12.4f}")

print("-" * 45)
print(
    f"-> Periodo identificado de la secuencia: {periodo_mixto} (Periodo completo = m)\n"
)

# 2. GENERADOR CONGRUENCIAL MULTIPLICATIVO
print("=" * 65)
print("2. GENERADOR CONGRUENCIAL MULTIPLICATIVO")
print("Parámetros: X0 = 13, a = 19, m = 128")
print("=" * 65)

tabla_mult, periodo_mult, esperado_mult, cumple_max = (
    generador_congruencial_multiplicativo(x0=13, a=19, m=128)
)

print(f"{'i':<5} | {'X_i':<8} | {'X_{i+1}':<10} | {'U_i ~ U(0,1)':<12}")
print("-" * 45)
for fila in tabla_mult:
    print(f"{fila[0]:<5} | {fila[1]:<8} | {fila[2]:<10} | {fila[3]:<12.4f}")

print("-" * 45)
print(f"-> Periodo real obtenido: {periodo_mult}")
print(f"-> Periodo máximo esperado (m/4): {int(esperado_mult)}")
print(
    f"-> ¿Alcanza el periodo máximo esperado?: {'SÍ' if cumple_max else 'NO'}"
)
print("=" * 65)