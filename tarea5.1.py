import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# 1. INTERVALOS DE CONFIANZA (10 RÉPLICAS INDEPENDIENTES)
# ==============================================================================
# Función que simula una corrida de una línea de espera M/M/1 (en minutos)
def simular_linea_espera(semilla, num_clientes=1000, tasa_llegada=0.8, tasa_servicio=1.0):
    rng = np.random.default_rng(semilla)
    tiempos_entre_llegadas = rng.exponential(1 / tasa_llegada, num_clientes)
    tiempos_servicio = rng.exponential(1 / tasa_servicio, num_clientes)

    llegadas = np.cumsum(tiempos_entre_llegadas)
    inicio_servicio = np.zeros(num_clientes)
    fin_servicio = np.zeros(num_clientes)
    espera_en_fila = np.zeros(num_clientes)

    for i in range(num_clientes):
        if i == 0:
            inicio_servicio[i] = llegadas[i]
        else:
            inicio_servicio[i] = max(llegadas[i], fin_servicio[i - 1])
        espera_en_fila[i] = inicio_servicio[i] - llegadas[i]
        fin_servicio[i] = inicio_servicio[i] + tiempos_servicio[i]

    return espera_en_fila

# Ejecutar 10 réplicas independientes (o reemplaza Y_i con tus 10 datos si ya los tienes)
n_replicas = 10
replicas_completas = [simular_linea_espera(semilla=100 + r) for r in range(n_replicas)]

# Tiempo de espera promedio en fila por cada réplica (Y_i)
# Si ya tienes los 10 valores de clase, comenta la siguiente línea y pon: Y_i = np.array([...])
Y_i = np.array([np.mean(rep) for rep in replicas_completas])

# Cálculos estadísticos con distribución t de Student (95% de confianza)
alpha = 0.05
gl = n_replicas - 1
Y_barra = np.mean(Y_i)
S2 = np.var(Y_i, ddof=1)          # Varianza muestral (ddof=1 divide entre n - 1)
S = np.sqrt(S2)                   # Desviación estándar muestral
t_critico = stats.t.ppf(1 - alpha / 2, df=gl)
error_estandar = S / np.sqrt(n_replicas)
margen_error = t_critico * error_estandar

ic_inferior = Y_barra - margen_error
ic_superior = Y_barra + margen_error

print("=" * 65)
print("1. ANÁLISIS DE INTERVALO DE CONFIANZA (95%) - LÍNEAS DE ESPERA")
print("=" * 65)
for idx, val in enumerate(Y_i, 1):
    print(f"   Réplica {idx:2d} (Y_{idx}): {val:.4f} min")

print("-" * 65)
print(f"   Media muestral (Ȳ):              {Y_barra:.4f} min")
print(f"   Varianza muestral (S²):          {S2:.4f} min²")
print(f"   Desviación estándar (S):         {S:.4f} min")
print(f"   Valor crítico t_(0.025, {gl}):      {t_critico:.4f}")
print(f"   Margen de error (±):             {margen_error:.4f} min")
print(f"   Intervalo de Confianza (95%):    [{ic_inferior:.4f}, {ic_superior:.4f}] min")
print("=" * 65)


# ==============================================================================
# 2. GRÁFICO CONCEPTUAL: PERIODO DE TRANSICIÓN VS. ESTADO ESTABLE
# ==============================================================================
# Promedio móvil transversal de las 10 réplicas (Procedimiento de Welch)
curva_promedio = np.mean(replicas_completas, axis=0)
# Suavizado con ventana móvil para visualizar claramente la tendencia
ventana = 40
curva_suavizada = np.convolve(curva_promedio, np.ones(ventana) / ventana, mode="valid")
clientes_eje = np.arange(1, len(curva_suavizada) + 1)

# Punto de corte (Warm-up period / Periodo de calentamiento)
punto_corte = 200
media_estable = np.mean(curva_suavizada[punto_corte:])

plt.figure(figsize=(11, 5.5))

# Zonas sombreadas
plt.axvspan(0, punto_corte, color="#FADBD8", alpha=0.55, label="Estado Transitorio (Warm-up Period)")
plt.axvspan(punto_corte, len(curva_suavizada), color="#D4EFDF", alpha=0.55, label="Estado Estable (Steady-State)")

# Curva de tiempo de espera y líneas de referencia
plt.plot(clientes_eje, curva_suavizada, color="#1B365D", linewidth=2, label="Tiempo de espera promedio (Método de Welch)")
plt.axvline(punto_corte, color="#C0392B", linestyle="--", linewidth=2, label=f"Punto de truncamiento (t₀ = {punto_corte} clientes)")
plt.axhline(media_estable, color="#1E8449", linestyle=":", linewidth=1.8, label=f"Media en estado estable (≈ {media_estable:.2f} min)")

# Anotaciones explicativas dentro del gráfico
plt.annotate(
    "SESGO INICIAL\n(Sistema inicia vacío:\ntiempos artificialmente bajos.\nEstos datos se descartan)",
    xy=(punto_corte * 0.45, curva_suavizada[int(punto_corte * 0.45)]),
    xytext=(25, max(curva_suavizada) * 0.78),
    fontsize=9.5,
    fontweight="bold",
    color="#922B21",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#C0392B", alpha=0.9),
    arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.5)
)

plt.annotate(
    "ESTADO ESTABLE (STEADY-STATE)\n(La distribución de probabilidad ya no\ndepende de las condiciones iniciales.\nAquí se recolectan datos válidos)",
    xy=(550, media_estable),
    xytext=(430, max(curva_suavizada) * 0.25),
    fontsize=9.5,
    fontweight="bold",
    color="#145A32",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#1E8449", alpha=0.9),
    arrowprops=dict(arrowstyle="->", color="#1E8449", lw=1.5)
)

plt.title("Análisis de Salida en Simulación: Estado Transitorio vs. Estado Estable", fontsize=13, fontweight="bold", color="#1B365D", pad=12)
plt.xlabel("Longitud de la corrida (Número de clientes atendidos)", fontsize=11)
plt.ylabel("Tiempo de espera promedio en fila (minutos)", fontsize=11)
plt.legend(loc="lower right", frameon=True, fontsize=9)
plt.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()

# Guardar imagen y mostrar en pantalla
plt.savefig("grafico_transitorio_vs_estable.png", dpi=300)
plt.show()