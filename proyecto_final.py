import math
import pandas as pd
import matplotlib.pyplot as plt

# ==============================================================================
# UNIDAD 3: GENERACIÓN DE NÚMEROS PSEUDOALEATORIOS (Congruencial Mixto)
# ==============================================================================
class GeneradorCongruencialMixto:
    """Implementa X_{n+1} = (a * X_n + c) mod m bajo el Teorema de Hull-Dobell."""
    def __init__(self, semilla=7, a=1664525, c=1013904223, m=2**32):
        self.x = semilla
        self.a = a
        self.c = c
        self.m = m

    def siguiente(self):
        self.x = (self.a * self.x + self.c) % self.m
        return self.x / self.m


# ==============================================================================
# UNIDAD 4: PRUEBAS ESTADÍSTICAS (Promedios, Kolmogorov-Smirnov y Corridas)
# ==============================================================================
def ejecutar_pruebas_estadisticas(semilla, n_muestra):
    gen = GeneradorCongruencialMixto(semilla=semilla)
    numeros = [gen.siguiente() for _ in range(n_muestra)]

    print(f"\n--- RESULTADOS DE VALIDACIÓN ESTADÍSTICA (Semilla={semilla}, N={n_muestra}) ---")
    print(f"Primeros 5 números R_i generados: {[round(r, 4) for r in numeros[:5]]}\n")

    # 1. Prueba de Promedios (Uniformidad de media = 0.5)
    promedio = sum(numeros) / n_muestra
    z_prom = abs((promedio - 0.5) * math.sqrt(n_muestra) / math.sqrt(1/12))
    z_crit = 1.96
    pasa_prom = z_prom < z_crit
    print(f"1. Prueba de Promedios (alpha=0.05):")
    print(f"   Media = {promedio:.4f} | Z_calc = {z_prom:.4f} < {z_crit} -> {'[APROBADA]' if pasa_prom else '[RECHAZADA]'}")

    # 2. Prueba de Kolmogorov-Smirnov (Bondad de ajuste uniforme)
    ordenados = sorted(numeros)
    d_mas = max(((i + 1) / n_muestra) - ordenados[i] for i in range(n_muestra))
    d_menos = max(ordenados[i] - (i / n_muestra) for i in range(n_muestra))
    d_max = max(d_mas, d_menos)
    d_crit = 1.36 / math.sqrt(n_muestra)
    pasa_ks = d_max < d_crit
    print(f"2. Prueba Kolmogorov-Smirnov (alpha=0.05):")
    print(f"   D_max = {d_max:.4f} | D_crit = {d_crit:.4f} -> {'[APROBADA]' if pasa_ks else '[RECHAZADA]'}")

    # 3. Prueba de Corridas Arriba y Abajo (Independencia)
    corridas = 1
    signos = [1 if numeros[i] > numeros[i - 1] else 0 for i in range(1, n_muestra)]
    for i in range(1, len(signos)):
        if signos[i] != signos[i - 1]:
            corridas += 1
    media_corridas = (2 * n_muestra - 1) / 3
    var_corridas = (16 * n_muestra - 29) / 90
    z_corridas = abs((corridas - media_corridas) / math.sqrt(var_corridas))
    pasa_corridas = z_corridas < z_crit
    print(f"3. Prueba de Corridas (Independencia, alpha=0.05):")
    print(f"   Corridas = {corridas} | Z_calc = {z_corridas:.4f} < {z_crit} -> {'[APROBADA]' if pasa_corridas else '[RECHAZADA]'}")

    return pasa_prom and pasa_ks and pasa_corridas


# ==============================================================================
# UNIDAD 5: GENERACIÓN DE VARIABLES ALEATORIAS NO-UNIFORMES (Transformada Inversa)
# ==============================================================================
def generar_demanda_inversa(r_i):
    """Distribución empírica de demanda diaria (botellas de aceite 1L)."""
    if r_i < 0.20:
        return 12
    elif r_i < 0.65:
        return 18
    elif r_i < 0.90:
        return 24
    else:
        return 30

def generar_lead_time_inversa(r_i):
    """Distribución empírica de tiempo de entrega del proveedor (días)."""
    if r_i < 0.50:
        return 1
    elif r_i < 0.85:
        return 2
    else:
        return 3


# ==============================================================================
# UNIDADES 2, 6 Y 7: MOTOR DE SIMULACIÓN DE INVENTARIOS (s, Q)
# ==============================================================================
def simular_una_corrida(params, s, Q, semilla, mostrar_bitacora=False):
    gen = GeneradorCongruencialMixto(semilla=semilla)
    inventario = params["inv_inicial"]
    capacidad_max = params["cap_maxima"]
    pedido_activo = False
    dias_entrega = 0

    costo_total = 0.0
    demanda_acum = 0
    ventas_acum = 0
    dias_quiebre = 0
    bitacora = []

    total_dias = params["dias_sim"] + params["warm_up"]

    for dia in range(1, total_dias + 1):
        recepcion = 0
        if pedido_activo:
            dias_entrega -= 1
            if dias_entrega == 0:
                espacio = capacidad_max - inventario
                recepcion = min(Q, espacio)
                inventario += recepcion
                pedido_activo = False

        r_dem = gen.siguiente()
        demanda = generar_demanda_inversa(r_dem)

        if inventario >= demanda:
            ventas = demanda
            faltantes = 0
            inventario -= demanda
        else:
            ventas = inventario
            faltantes = demanda - inventario
            inventario = 0

        costo_orden = 0.0
        lead_time = "-"
        if inventario <= s and not pedido_activo:
            pedido_activo = True
            r_lt = gen.siguiente()
            dias_entrega = generar_lead_time_inversa(r_lt)
            lead_time = dias_entrega
            costo_orden = params["K_ordenar"]

        costo_dia = costo_orden + (inventario * params["h_mantener"]) + (faltantes * params["p_faltante"])
        en_warm_up = dia <= params["warm_up"]

        if not en_warm_up:
            costo_total += costo_dia
            demanda_acum += demanda
            ventas_acum += ventas
            if faltantes > 0:
                dias_quiebre += 1

        if mostrar_bitacora:
            bitacora.append({
                "Día": dia,
                "Fase": "Transición" if en_warm_up else "Estable",
                "Recep.": recepcion,
                "Demanda": demanda,
                "Ventas": ventas,
                "Faltante": faltantes,
                "Inv.Final": inventario,
                "LeadTime": lead_time,
                "Costo($)": round(costo_dia, 2)
            })

    nivel_servicio = (ventas_acum / demanda_acum) * 100 if demanda_acum > 0 else 100.0
    if mostrar_bitacora:
        return costo_total, nivel_servicio, dias_quiebre, pd.DataFrame(bitacora)
    return costo_total, nivel_servicio, dias_quiebre


def simular_con_intervalos_confianza(params, s, Q):
    num_rep = params["replicas"]
    costos, servicios, quiebres = [], [], []

    for r in range(1, num_rep + 1):
        semilla_rep = params["semilla"] + (r * 37)
        c, ns, q = simular_una_corrida(params, s, Q, semilla_rep)
        costos.append(c)
        servicios.append(ns)
        quiebres.append(q)

    media_c = sum(costos) / num_rep
    var_c = sum((x - media_c) ** 2 for x in costos) / (num_rep - 1)
    std_c = math.sqrt(var_c)
    t_crit = 2.045 if num_rep >= 30 else 2.262
    margen = t_crit * (std_c / math.sqrt(num_rep))

    return {
        "Política (s, Q)": f"({s}, {Q})",
        "Cajas": Q // 12,
        "Costo Medio ($)": round(media_c, 2),
        "Margen Error ($)": round(margen, 2),
        "IC 95% Inf ($)": round(media_c - margen, 2),
        "IC 95% Sup ($)": round(media_c + margen, 2),
        "Servicio (%)": round(sum(servicios) / num_rep, 2),
        "Días Quiebre": round(sum(quiebres) / num_rep, 2)
    }


# ==============================================================================
# GENERACIÓN DE GRÁFICAS PARA EL REPORTE EJECUTIVO (Requisito Rúbrica 25%)
# ==============================================================================
def generar_graficas_reporte(params):
    """Genera y guarda dos figuras PNG listas para insertar en Word/PDF."""
    escenarios = [(18, 36), (30, 48), (36, 48), (42, 60)]
    resultados = [simular_con_intervalos_confianza(params, s, Q) for s, Q in escenarios]
    df_comp = pd.DataFrame(resultados)

    # --- FIGURA 1: Comportamiento diario del inventario (Actual vs Propuesta) ---
    _, _, _, df_actual = simular_una_corrida(params, 18, 36, params["semilla"], mostrar_bitacora=True)
    _, _, _, df_optima = simular_una_corrida(params, 36, 48, params["semilla"], mostrar_bitacora=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Subgráfica 1: Evolución del inventario
    ax1.plot(df_actual["Día"], df_actual["Inv.Final"], marker="o", linestyle="--", color="#d9534f", label="Actual (s=18, Q=36)")
    ax1.plot(df_optima["Día"], df_optima["Inv.Final"], marker="s", linestyle="-", color="#2b5c8f", label="Propuesta (s=36, Q=48)")
    ax1.axvline(x=params["warm_up"], color="gray", linestyle=":", label=f"Fin Warm-up (Día {params['warm_up']})")
    ax1.axhline(y=36, color="#2b5c8f", alpha=0.3, linestyle="-.", label="Punto Reorden Propuesto (s=36)")
    ax1.set_title("Dinámica Diaria de Inventario: Abarrotes 'La Espiga'")
    ax1.set_xlabel("Día Simulado")
    ax1.set_ylabel("Inventario Final (Botellas)")
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(True, alpha=0.3)

    # Subgráfica 2: Comparación de Costos con IC 95% y Nivel de Servicio
    politicas = df_comp["Política (s, Q)"]
    costos = df_comp["Costo Medio ($)"]
    errores = df_comp["Margen Error ($)"]

    colores = ["#d9534f", "#f0ad4e", "#5cb85c", "#5bc0de"]
    bars = ax2.bar(politicas, costos, yerr=errores, capsize=6, color=colores, edgecolor="black", alpha=0.85)
    ax2.set_title(f"Costo Total Mensual e IC 95% ({params['replicas']} Réplicas)")
    ax2.set_xlabel("Política de Inventario (s, Q)")
    ax2.set_ylabel("Costo Total Promedio ($ MXN)")
    ax2.grid(axis="y", alpha=0.3)

    for bar, srv in zip(bars, df_comp["Servicio (%)"]):
        yval = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, yval + 45, f"${yval:.0f}\n({srv}% serv.)", ha="center", va="bottom", fontsize=8, fontweight="bold")

    plt.tight_layout()
    nombre_archivo = "graficas_proyecto_la_espiga.png"
    plt.savefig(nombre_archivo, dpi=300)
    print(f"\n[OK] Gráficas generadas y guardadas exitosamente como '{nombre_archivo}'.")
    plt.show()


# ==============================================================================
# INTERFAZ DE MENÚS INTERACTIVOS
# ==============================================================================
def leer_entero(mensaje, default, minimo=1):
    entrada = input(f"{mensaje} [Actual: {default}]: ").strip()
    if not entrada:
        return default
    try:
        val = int(entrada)
        return val if val >= minimo else default
    except ValueError:
        return default

def leer_flotante(mensaje, default, minimo=0.0):
    entrada = input(f"{mensaje} [Actual: {default}]: ").strip()
    if not entrada:
        return default
    try:
        val = float(entrada)
        return val if val >= minimo else default
    except ValueError:
        return default

def menu_configurar_parametros(params):
    print("\n=== CONFIGURACIÓN DE PARÁMETROS: ABARROTES 'LA ESPIGA' ===")
    params["semilla"] = leer_entero("Semilla inicial X_0", params["semilla"], 1)
    params["K_ordenar"] = leer_flotante("Costo de ordenar K ($/pedido)", params["K_ordenar"], 0)
    params["h_mantener"] = leer_flotante("Costo de mantener h ($/botella-día)", params["h_mantener"], 0)
    params["p_faltante"] = leer_flotante("Costo por faltante p ($/botella)", params["p_faltante"], 0)
    params["inv_inicial"] = leer_entero("Inventario inicial (botellas)", params["inv_inicial"], 0)
    params["cap_maxima"] = leer_entero("Capacidad máxima de bodega (botellas)", params["cap_maxima"], 12)
    params["warm_up"] = leer_entero("Días de calentamiento (warm-up)", params["warm_up"], 0)
    params["dias_sim"] = leer_entero("Días efectivos a simular", params["dias_sim"], 1)
    params["replicas"] = leer_entero("Número de réplicas Monte Carlo", params["replicas"], 2)

def menu_principal():
    params = {
        "semilla": 7, "K_ordenar": 85.0, "h_mantener": 0.25, "p_faltante": 11.50,
        "inv_inicial": 60, "cap_maxima": 120, "warm_up": 5, "dias_sim": 30, "replicas": 30
    }

    while True:
        print("\n" + "=" * 64)
        print("  SIMULADOR DE INVENTARIOS - ABARROTES 'LA ESPIGA' (PROYECTO FINAL)")
        print("=" * 64)
        print("1. Configurar parámetros de la tienda y simulación")
        print("2. [Validación] Ejecutar pruebas estadísticas al generador R_i")
        print("3. [Escenario Individual] Simular 1 política (s, Q) con bitácora")
        print("4. [Comparativa] Evaluar políticas con Intervalos de Confianza 95%")
        print("5. [Gráficas] Generar y exportar gráficas para el Reporte Ejecutivo")
        print("6. Salir")
        print("-" * 64)

        opcion = input("Selecciona una opción (1-6): ").strip()

        if opcion == "1":
            menu_configurar_parametros(params)
        elif opcion == "2":
            n = leer_entero("\nCantidad de números R_i a evaluar", 1000, 35)
            ejecutar_pruebas_estadisticas(params["semilla"], n)
        elif opcion == "3":
            s = leer_entero("\nIngresa Punto de Reorden s (botellas)", 30, 0)
            Q = leer_entero("Ingresa Cantidad a Pedir Q (botellas)", 48, 12)
            costo, servicio, quiebres, df_bitacora = simular_una_corrida(params, s, Q, params["semilla"], True)
            print(f"\n{df_bitacora.to_string(index=False)}")
            print(f"\n>>> Fase estable ({params['dias_sim']} días): Costo = ${costo:.2f} | Servicio = {servicio:.2f}% | Quiebres = {quiebres}")
        elif opcion == "4":
            escenarios = [(18, 36), (30, 48), (36, 48), (42, 60)]
            resultados = [simular_con_intervalos_confianza(params, s, Q) for s, Q in escenarios]
            df_comp = pd.DataFrame(resultados).sort_values(by="Costo Medio ($)")
            print("\n=== TABLA COMPARATIVA CON INTERVALOS DE CONFIANZA AL 95% ===")
            print(df_comp.drop(columns=["Margen Error ($)"]).to_string(index=False))
        elif opcion == "5":
            generar_graficas_reporte(params)
        elif opcion == "6":
            break

if __name__ == "__main__":
    menu_principal()