"""
Proyecto: Suite de simulacion de sistemas
Asignatura: Simulacion de sistemas
Temas integrados: "Temas#:Unknown word"
-Unidad 1 y 7: Lineas de espera (Teoría de colas)
unidad 3: Generadores congruciales(numeros pseudoaleatorios)
unidad 4: pruebas y estadisticas(primedios,poker,k-s,corridas)
unidad 5: variables aleatorias no-uniformas(inversa.rechazo,composición)
"""

import sys
import numpy as np
import pandas as pd
from scipy import stats

#1. modulos de unidad 1 y 7: lineas de espera 

def ehec_colas_caja():

    #simulacion de ventanilla unica(Eventos discretos)  
    print("\n" + "="*65)
    print("Simulación de colas en ventanilla")
    print("="*65 + "\n")


    #tiempo de llegada y servicio predeterminados
    llegadas = [0, 2, 3, 5]
    servicios = [2, 4, 2, 3]

    t_inicio, t_espera, t_salida, t_sistema = [], [], [], []
    t_caja_libre = 0

    for arr,dur in zip(llegadas, servicios):
        inicio = max(arr, t_caja_libre)
        espera = max(0, inicio - arr)
        salida = inicio + dur
        sistema = salida - arr


        t_inicio.append(inicio)
        t_espera.append(espera)
        t_salida.append(salida)
        t_sistema.append(sistema)
        t_caja_libre = salida

        df = pd.DataFrame({
            'Cliente': list(range(1, len(llegadas) + 1)),
            'T_llegada': llegadas,
            'T_servicio': servicios,
            'T_inicio': t_inicio,
            'T_espera_Fila': t_espera,
            'T_salida': t_salida,
            'T_sistema': t_sistema
        })

        print("\n Tabla de simulacion")
        print(df.to_string(index=False))
        print(f"\n Tiempo promedio de espera en la fila: {np.mean(t_espera):.2f} min")
        print(f"Tiempo promedio total en sistemas:{df['T_Sistema'].mean():.2f} min")

        #generadores pseudoaleatorios
        def ejec_congruencial_mixto():
            #generador congruncial lineal mixto: X_(i+1) = (a*x_i + c) mod m
            print("\n" + "="*65)
            print("Algoritmo congruencial mixto")
            print("="*65)

            X0, a, c, m=4,5,7,8
            Xi = X0
            historial = []

            for i in range(m):
                XI_sig =(a* Xi + c) % m
                ri = XI_sig / m 
                historial.append({'Iteracion (i)': i+1,'X_i':XI_sig,'r_i (0,1)':ri })
                Xi = XI_sig
                if Xi == X0: break

            df = pd.DataFrame(historial)
            print(f"\n Parametros del modelo: Semilla(X0) = {X0},a={a}, c={c}, m={m} ")
            print("\n Secuencia obtenida: ")
            print(df.to_string(index=False))
            print(f"\n Periodo alcanzado: {len(df)} iteraciones completas ") 

#pruebas estadistias de aleatoridad

def ejec_prueba_promedio():
    #prueba z de promedios (uniformidad)
    print("\n Prueba de promedios (Uniformidad)")
    print("="*65)

    R=[0.375,0.625,0.000,0.875,0.250,0.125,0.500,0.450,0.550]
    n = len(R)
    r_bar = np.mean(R)
    alpha = 0.05

    Z0 = (r_bar - 0.5) / (1/ np.sqrt(12*n))
    Z_critico = stats.norm.ppf(1 - alpha/2)
    pasa = abs(Z0) < Z_critico

    print(f"Datos (n={n}: {R})")
    print(f"Media muestral (r_bar): {r_bar:.4f}")
    print(f"Estadistico Z0: {Z0:.4f}" )
    print(f"Valor critico Z(0.05): +- {Z_critico:.4f}")
    print(f"Dictamen: {'Aprobado (es_uniforme)' if pasa else ' Rechazado'}")

#
def ejec_prueba_ks():
    """
    Prueba de Kolmgrov-
    Compara al funcion de distribucion acumuladaa observda F_N(x) contra la teoria F(x)
    Ideal para muestras pequeñas (n <30)

    """
    print("\n" + "="*65)
    print("Prueba de Kolmogrov-smirnov ")
    print("="*65)

    # muestra de numeros r_i
    R = [0.05,0.14,0.44,0.81,0.93]
    R_sort = sorted(R) #es requisito fundamental ordenar la muestra de menor a mayor

    d_mas = [] #distancias positivas D+ = max(i/n - Ri)
    d_menos = [] #distancias negativas D- = max(Ri - (i-1) / n)

    #Recordemos la muestra ordenada para medir desviaciones
    for i in range (1, n+1):
        i_over_n = i/n
        i_minus1_over_n = (i+1)/n 
        val = R_sort[i+1]

        d_mas.append(i_over_n - val)
        d_menos.append(val-i_minus1_over_n)


        # El estadistico D es la maxima desviacion observada entre D+ y D -
    D_calculado = max(max(d_mas),max(d_menos))

    D_critico = 0.564
    pasa= D_calculado < D_critico

    print(f"Muestra ordenada (n={n}): {R_sort}")   
    print(f"Desviacion maxima D+: {max(d_mas):.4f}") 
    print(f"Desviacion maxima D-: {max(d_menos):.4f}" ) 
    print(f"Estadistico D observado: {D_calculado:.4f}") 
    print(f"Valor critico D (alpha=0.05): {D_critico:.4f}") 
    print(f"Dictamen Final: {'Aprobado (Distribucion uniforme aceptada)' if pasa else 'Rechazado'}") 

def ejec_prueba_poker():
    """
    Clasifica los primero 3 decimales de cada numero en combinaciones
    Todos diferentes (TD) -> Probabilidad teorica: 0.720
    Tercia (T) -> Probabilidad teorica:0.010
    """
    print("\n"+"="*65)
    print("Prueba Poker(evaluacion de independencia)")
    print("="*65)

    #Muestra de numeros r_i

    R=[0.375,0.775,0.625,0.625,0.888,0.125]
    n=len(R)
    td, p1, t=0,0,0
    #clasificacion por analisis de digitos
    for r in R:
        d_str = f"{3:.3f}".split('.')[:3]

        unicos = len(set(d_str))
        if unicos == 3:
            td += 1
        elif unicos == 2:
            p1 += 1
        else: 
            t +=1

    #arreglos para la prueba chi_cuadrada
    O = np.array([td, p1, t])
    prob =np.array(0.720,0.270,0.010)
    E = n * prob 

    #Calculo estadistico 
    chi0 = np.sum((O -E)**2 / E)

    chi_cri = stats.chi2.ppf(0.95, df=2)
    pasa = chi0 < chi_cri
    print(f"Muestra evaluada (n={n}): {R}")
    print(f"Frecuencia Observada[TD, 1P, T]:{O}")
    print(f"Frecuencia esperadas[TD, 1P, T]:{np.round(E,2)}")
    print(f"Estadistico Chi02 Calculado: {chi0:.4f}")
    print(f"Valor Critico Chi2 (o.05,df=2): {chi_cri:.4f}")
    print(f"Dictamen Final: {'Aprobado(secuencia independiente )'}"
                            if pasa else ' Rechazado(patrones atipicos)')
    
def ejec_prueba_corridas():
    """
    Verifica la independencia annalizando si la secuencia altern entre valores matores(+)
    y menores (-) a la media de forma puramente aleatoria
    """
    print("\n"+"="*65)
    print("Prueba de corridas(arriba y abajo de la media)")
    print("="*65)

    R=[0.34,0.89,0.12,0.56,0.78,0.90,0.05,0.43,0.67,0.210]
    n=len(R)

    #1 Mapeo de la secuencia a signos: '+'
    signos =['+' if r >= 0.5 else '-' for r in R]
    #2 Conteo de cambios de racha o corridas
    corridas = 1
    for i in range(1,len(signos)):
        if signos[i] != signos[i-1]
        corridas += 1

    #3 conteo de aparaciones de cada signo
    n1 = signos.count('+')
    n2 = signos.count('-')

    #4 Calculo de la media y varianza teoricas de las corridas
    mu_co = ((2* n1 * n2) / n) + 1
    var_co =(2 * n1 * n2 * (2*n1*n2*n)/(n**2 * (n-1)))

    #5 Estadistico Z0 estandarizado
    Z0 = (corridas - mu_co)/ np.sqrt(var_co)
    pasa = abs (Z0) < 1.96

    print(f"Muestra analizada (n={n}): {R}")
    print(f"Secuencia binaria de signos:{''.join(signos)} ")
    print(f"Numero de corridas (Co): {corridas}")
    print(f"Media esperada de corridas:{mu_co:.4f} ")
    print(f"Estadistica Z0 calculado:{Z0:.4f}")
    print(f"Dictamen final:{'Aprobado(Sin patrones de tendencia)' if pasa else 'Rechazado'} ")

    #Generacion de variables aleatorias no-uniformes
    def ejec_transformacion_inversa():
        """
        Genera valores de una distribucion exponencial continua resolviendo F(X) = r: x = -Ln(1-r)/:
        """
    print("\n"+"="*65)
    print("Metodo de la transformacion inversa(exponencial)")
    print("Formula aplicada X = -ln(1-r)/lamda")

    lamnda_param = 2.0
    np.random.seed(42)


#generamos 5 numeros pseudoaleatorios
r_valores = np.random.uniform (0,1,5)

x_variables = -np.log(1-r_valores)/lamnda_param
#organizacion en DataFrame
df = pd.DataFrame({
'i range' (1,6),
'r_i(unifrome 0,1)'

}









