import numpy as np
from scipy import stats
from collections import Counter

# ==============================================================================
# 1. CARGA DE DATOS (100 números pseudoaleatorios U_i)
# ==============================================================================
# Reemplaza esta lista con los 100 números del archivo anexo de tu clase:
# Ejemplo: U = np.loadtxt("numeros.txt")
np.random.seed(42)
U = np.round(np.random.uniform(0, 1, 100), 5)

n = len(U)
alpha = 0.05  # Nivel de confianza del 95%

print(f"Total de datos analizados (n): {n}")
print(f"Nivel de significancia (alpha): {alpha}\n" + "=" * 65)


# ==============================================================================
# 1. PRUEBA DE LOS PROMEDIOS (H0: mu = 0.5)
# ==============================================================================
def prueba_promedios(datos, alpha=0.05):
    n = len(datos)
    x_barra = np.mean(datos)
    # Estadístico Z0 = ((x_barra - 0.5) * sqrt(n)) / sqrt(1/12)
    z_0 = ((x_barra - 0.5) * np.sqrt(n)) / np.sqrt(1 / 12)
    z_critico = stats.norm.ppf(1 - alpha / 2)

    print("\n1. PRUEBA DE LOS PROMEDIOS")
    print(f"   Promedio muestral (x):  {x_barra:.5f}")
    print(f"   Estadistico Z0:         {z_0:.5f}")
    print(f"   Valor critico Z_(alpha/2):  +/-{z_critico:.5f}")
    if abs(z_0) < z_critico:
        print("   Veredicto: SE ACEPTA H0 (La media es estadisticamente igual a 0.5).")
    else:
        print("   Veredicto: SE RECHAZA H0 (La media difiere de 0.5).")


# ==============================================================================
# 2. PRUEBA DE FRECUENCIAS (CHI-CUADRADA, k = 10 subintervalos)
# ==============================================================================
def prueba_frecuencias(datos, k=10, alpha=0.05):
    n = len(datos)
    # Dividir [0, 1] en k=10 subintervalos de igual amplitud
    observadas, bordes = np.histogram(datos, bins=np.linspace(0, 1, k + 1))
    esperadas = np.full(k, n / k)

    chi2_0 = np.sum(((observadas - esperadas) ** 2) / esperadas)
    gl = k - 1
    chi2_critico = stats.chi2.ppf(1 - alpha, df=gl)

    print("\n2. PRUEBA DE FRECUENCIAS (CHI-CUADRADA)")
    print("   Intervalo     | Obs (Oi) | Esp (Ei) | (Oi - Ei)^2 / Ei")
    print("   " + "-" * 53)
    for i in range(k):
        aporte = ((observadas[i] - esperadas[i]) ** 2) / esperadas[i]
        print(f"   [{bordes[i]:.1f}, {bordes[i+1]:.1f}{']' if i==k-1 else ')'}   |    {observadas[i]:2d}    |   {esperadas[i]:5.1f}  |     {aporte:.4f}")

    print(f"\n   Estadistico chi2_0:             {chi2_0:.5f}")
    print(f"   Valor critico chi2_(alpha={alpha:.2f}, {gl}):   {chi2_critico:.5f}")
    if chi2_0 < chi2_critico:
        print("   Veredicto: SE ACEPTA H0 (Los numeros siguen una distribucion uniforme).")
    else:
        print("   Veredicto: SE RECHAZA H0 (Los numeros no son uniformes).")


# ==============================================================================
# 3. PRUEBA DE KOLMOGOROV-SMIRNOV (K-S)
# ==============================================================================
def prueba_ks(datos, alpha=0.05):
    n = len(datos)
    ordenados = np.sort(datos)
    i = np.arange(1, n + 1)

    # F_n(x) = i / n  y  F_n_prev(x) = (i - 1) / n
    d_mas = np.max((i / n) - ordenados)
    d_menos = np.max(ordenados - ((i - 1) / n))
    d_0 = max(d_mas, d_menos)

    # Valor crítico D_(alpha, n): para n > 35, aproximación estándar 1.36 / sqrt(n)
    # También se puede consultar la distribución exacta ksone de scipy
    d_critico = stats.ksone.ppf(1 - alpha / 2, n)

    print("\n3. PRUEBA DE KOLMOGOROV-SMIRNOV (K-S)")
    print(f"   Estadistico D+:           {d_mas:.5f}")
    print(f"   Estadistico D-:           {d_menos:.5f}")
    print(f"   Estadistico D = max(D+,D-): {d_0:.5f}")
    print(f"   Valor critico D_(alpha={alpha:.2f},{n}): {d_critico:.5f}")
    if d_0 < d_critico:
        print("   Veredicto: SE ACEPTA H0 (Uniformidad continua validada).")
    else:
        print("   Veredicto: SE RECHAZA H0 (Se rechaza uniformidad).")


# ==============================================================================
# 4. PRUEBA DEL PÓKER (Combinaciones de 5 dígitos decimales)
# ==============================================================================
def clasificar_mano_poker(num):
    # Extraer exactamente los primeros 5 dígitos decimales (rellenando con ceros a la derecha)
    decimales = f"{num:.5f}".split(".")[1][:5]
    conteos = sorted(Counter(decimales).values(), reverse=True)

    if conteos == [1, 1, 1, 1, 1]:
        return "Todos diferentes (TD)"
    elif conteos == [2, 1, 1, 1]:
        return "Un par (1P)"
    elif conteos == [2, 2, 1]:
        return "Dos pares (2P)"
    elif conteos == [3, 1, 1]:
        return "Tercia (T)"
    elif conteos == [3, 2]:
        return "Full (F)"
    elif conteos == [4, 1]:
        return "Póker (P)"
    elif conteos == [5]:
        return "Quintilla (Q)"


def prueba_poker(datos, alpha=0.05):
    n = len(datos)
    categorias = [
        ("Todos diferentes (TD)", 0.3024),
        ("Un par (1P)",           0.5040),
        ("Dos pares (2P)",        0.1080),
        ("Tercia (T)",            0.0720),
        ("Full (F)",              0.0090),
        ("Póker (P)",             0.0045),
        ("Quintilla (Q)",         0.0001),
    ]

    manos = [clasificar_mano_poker(x) for x in datos]
    conteo_obs = Counter(manos)

    print("\n4. PRUEBA DEL POKER (5 DIGITOS DECIMALES)")
    print("   Categoria             | Prob. Teorica | Obs (Oi) | Esp (Ei)")
    print("   " + "-" * 61)

    obs_list = []
    esp_list = []
    for nombre, prob in categorias:
        oi = conteo_obs[nombre]
        ei = n * prob
        obs_list.append(oi)
        esp_list.append(ei)
        print(f"   {nombre:<21} |    {prob:.4f}     |    {oi:2d}    |  {ei:6.2f}")

    # Nota estadística: Cuando n=100, Full (0.90), Póker (0.45) y Quintilla (0.01) tienen Ei < 5.
    # Formalmente se agrupan las clases con Ei < 5 en una sola clase combinada para cumplir el criterio de Chi-cuadrada.
    obs_agrup = []
    esp_agrup = []
    acum_o, acum_e = 0, 0.0
    for oi, ei in zip(obs_list, esp_list):
        if ei < 5:
            acum_o += oi
            acum_e += ei
        else:
            if acum_e > 0:
                obs_agrup.append(acum_o)
                esp_agrup.append(acum_e)
                acum_o, acum_e = 0, 0.0
            obs_agrup.append(oi)
            esp_agrup.append(ei)

    if acum_e > 0:
        obs_agrup.append(acum_o)
        esp_agrup.append(acum_e)

    chi2_0 = np.sum(
        ((np.asarray(obs_agrup) - np.asarray(esp_agrup)) ** 2)
        / np.asarray(esp_agrup)
    )
    gl = len(obs_agrup) - 1
    chi2_critico = stats.chi2.ppf(1 - alpha, df=gl)

    print("\n   Clases agrupadas para Ei >= 5:")
    print("   " + " | ".join(
        f"Oi={oi:d}, Ei={ei:.2f}"
        for oi, ei in zip(obs_agrup, esp_agrup)
    ))
    print(f"\n   Estadistico chi2_0:             {chi2_0:.5f}")
    print(f"   Valor critico chi2_(alpha={alpha:.2f}, {gl}):   {chi2_critico:.5f}")
    if chi2_0 < chi2_critico:
        print("   Veredicto: SE ACEPTA H0 (La distribucion del poker es consistente).")
    else:
        print("   Veredicto: SE RECHAZA H0 (La distribucion del poker no es consistente).")


# ==============================================================================
# EJECUCIÓN DE LAS 4 PRUEBAS
# ==============================================================================
prueba_promedios(U, alpha)
prueba_frecuencias(U, k=10, alpha=alpha)
prueba_ks(U, alpha)
prueba_poker(U, alpha)