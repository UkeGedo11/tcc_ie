# funciones_financieras.py
# Simulador avanzado de proyectos de inversión empresarial

import numpy as np

# ----------------------------------------------------------------------
# ZONA DE KEVIN: Funciones Core de Valoración (VPN y TIR)
# ----------------------------------------------------------------------

def calcular_vpn(tasa, flujos_netos):
    """
    Calcula el Valor Presente Neto (VPN) de una serie de flujos de caja.
    
    IMPLEMENTACIÓN PURA DE LA FÓRMULA DEL VPN.
    """
    if not flujos_netos or len(flujos_netos) < 2:
        return 0.0
    
    # [KEVIN]: El VPN se calcula sumando el valor presente de los flujos futuros
    # y restando (o sumando si ya es negativo) la inversión inicial.
    inversion_inicial = flujos_netos[0]
    flujos_futuros = flujos_netos[1:]
    valor_presente_flujos = 0.0
    
    try:
        if tasa <= 0.0000001:
            # [KEVIN]: Si la tasa es cero, el VPN es la simple suma aritmética de todos los flujos.
            # Para tasa cero o casi cero, el VPN es la suma de los flujos
            return np.sum(flujos_netos)

        # [KEVIN]: Itera sobre cada flujo futuro para traerlo a valor presente (descuento).
        # Sumamos el Valor Presente de cada flujo futuro
        for t in range(len(flujos_futuros)):
            flujo = flujos_futuros[t]
            periodo = t + 1  
            
            # Fórmula: Flujo_t / (1 + Tasa)^t
            valor_presente_flujos += flujo / ((1 + tasa) ** periodo)

        # [KEVIN]: El VPN es la suma de los valores presentes menos la Inversión (que es negativa).    
        # VPN = Valor Presente de Flujos Futuros + Inversión Inicial (la cual es negativa)
        vpn = valor_presente_flujos + inversion_inicial
        
        return vpn
        
    except Exception:
        return 0.0

def calcular_tir(flujos_netos):
    """
    Calcula la Tasa Interna de Retorno (TIR). Usa numpy.irr.
    """
    try:
        # [KEVIN]: Utiliza la función IRR de NumPy para encontrar la tasa que hace el VPN cero.
        # Devuelve np.nan si el cálculo no converge (TIR no existe).
        return np.irr(flujos_netos)
    except:
        return np.nan 

# ----------------------------------------------------------------------
# ZONA JADER: Lógica de Flujo de Caja (Generación y Ajuste Fiscal)
# ----------------------------------------------------------------------
def generar_flujo_neto(inversion, ingresos, egresos, tasa_impuesto, depreciacion=0):
    """
    Genera el Flujo de Caja Neto después de impuestos y considerando el ahorro fiscal por depreciación.
    """
    if not ingresos or len(ingresos) != len(egresos):
        raise ValueError("Las listas de ingresos y egresos deben tener la misma longitud.")

    flujos_netos = [-inversion] 

    for i in range(len(ingresos)):
        # 1. Utilidad Antes de Impuestos y Depreciación (UAII o EBIT)
        uaii = ingresos[i] - egresos[i]
        
        # 2. Utilidad Antes de Impuestos (Base imponible)
        utilidad_antes_impuestos = uaii - depreciacion
        
        # 3. Impuestos a Pagar (solo se pagan si hay utilidad positiva)
        impuestos = max(0, utilidad_antes_impuestos * tasa_impuesto)
        
        # 4. Flujo Neto de Caja: (UAII - Impuestos) + Depreciación (Escudo Fiscal)
        flujo_neto_periodo = uaii - impuestos + depreciacion
        flujos_netos.append(flujo_neto_periodo)

    return flujos_netos

# ----------------------------------------------------------------------
# ZONA DANIEL: Modelado Operacional y Curva VPN
# ----------------------------------------------------------------------
def generar_flujos_operacionales(num_periodos, unidades_base, precio_unitario, costo_unitario, crecimiento_anual=0.0):
    """
    Genera listas de Ingresos y Egresos Operacionales basándose en un modelo de unidades.
    """
    ingresos = []
    egresos = []
    
    for t in range(1, num_periodos + 1):
        unidades_t = unidades_base * ((1 + crecimiento_anual) ** (t - 1))
        ingreso_t = unidades_t * precio_unitario
        egreso_t = unidades_t * costo_unitario
        
        ingresos.append(ingreso_t)
        egresos.append(egreso_t)
        
    return ingresos, egresos

# ----------------------------------------------------------------------
# ZONA ALDAIR: Métrica de Liquidez (Payback)
# ----------------------------------------------------------------------
def calcular_payback_period(flujos_netos):
    """
    Calcula el Periodo de Recuperación (Payback Period) de la inversión.
    """
    if not flujos_netos or flujos_netos[0] >= 0:
        return np.nan 

    flujos_acumulados = np.cumsum(flujos_netos)

    for t in range(1, len(flujos_acumulados)):
        if flujos_acumulados[t] >= 0:
            flujo_anterior_acumulado = flujos_acumulados[t-1]
            flujo_periodo_actual = flujos_netos[t]

            brecha_a_cubrir = abs(flujo_anterior_acumulado)
            
            if flujo_periodo_actual == 0:
                 return np.nan 
                 
            payback = (t - 1) + (brecha_a_cubrir / flujo_periodo_actual)
            return payback
            
    return np.nan

# ----------------------------------------------------------------------
# ZONA DANIEL: Modelado Operacional y Curva VPN
# ----------------------------------------------------------------------
def generar_curva_vpn(flujos_netos, max_tasa=0.5):
    """
    Genera una serie de valores VPN para un rango de tasas de descuento.
    """
    # Genera un rango de 100 tasas desde 0% hasta la tasa máxima (ej: 50%)
    tasas = np.linspace(0.0, max_tasa, 100)
    # Calcula el VPN para cada tasa del rango (usando la función ya validada)
    vpns = [calcular_vpn(tasa, flujos_netos) for tasa in tasas]
    
    return tasas, vpns