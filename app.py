# app.py
# Simulador Avanzado de Proyectos de Inversión Empresarial
# Implementación de Modelado Financiero AUTOMÁTICO por Unidad

# ----------------------------------------------------------------------
# ZONA KEVIN: Configuración de UI y Presentación de Métricas Clave
# ----------------------------------------------------------------------
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# Las funciones son importadas desde 'funciones_financieras.py'
from funciones_financieras import (
    generar_flujo_neto, 
    calcular_vpn, 
    calcular_tir, 
    generar_curva_vpn,
    calcular_payback_period,
    generar_flujos_operacionales 
)

# --- Configuración de Página (ESTILO MEJORADO) ---
st.set_page_config(
    page_title="💰 Simulador de Inversión Empresarial",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("💼 Simulador de Proyectos de Inversión Empresarial")
st.markdown("### Análisis de Viabilidad: VPN, TIR, IR y Payback Neto")
st.markdown("---") 

# --- Barra Lateral para Parámetros Globales ---
st.sidebar.header("Parámetros Económicos Globales")
st.sidebar.markdown("**Actualidad Económica y Riesgo**")

# Parámetro de Tasa de Descuento (TMAR)
tasa_descuento = st.sidebar.slider(
    "Tasa Mínima Atractiva de Retorno (TMAR - Costo de Capital):",
    min_value=0.01, max_value=0.30, value=0.10, step=0.01, format="%.2f",
    help="Tasa de corte mínima que la empresa acepta. Refleja el costo de oportunidad."
)
st.sidebar.metric(
    label="TMAR Actual", 
    value=f"{tasa_descuento*100:,.2f}%"
)

# Parámetro de Impuestos
tasa_impuesto = st.sidebar.slider(
    "Tasa de Impuesto Corporativo:",
    min_value=0.0, max_value=0.50, value=0.30, step=0.01, format="%.2f",
    help="Tasa efectiva de impuesto a las ganancias a aplicar sobre la utilidad."
)
st.sidebar.metric(
    label="Tasa de Impuesto", 
    value=f"{tasa_impuesto*100:,.2f}%"
)

# Uso de TABS para organizar la interfaz
tab_modelado, tab_resultados = st.tabs(["📊 Modelado y Flujos de Caja", "📈 Resultados y Decisión Final"])

with tab_modelado:
    st.subheader("1. Definición de la Inversión y Parámetros del Proyecto")

    # Definición de la vida útil del proyecto
    num_periodos = st.number_input(
        "Vida Útil del Proyecto (Años):", 
        min_value=1, max_value=10, value=5, step=1,
        help="Número de años durante los cuales se generarán los flujos de caja."
    )

    # Definición de la Inversión Inicial
    inversion_inicial = st.number_input(
        "Inversión Inicial Requerida (Año 0):", 
        min_value=10000.0, value=500000.0, step=10000.0, format="%.2f",
        help="El desembolso inicial requerido para el proyecto."
    )

    # Definición de la Depreciación (para ahorro fiscal)
    depreciacion_sugerida = inversion_inicial / num_periodos if num_periodos and inversion_inicial > 0 else 0.0
    depreciacion_anual = st.number_input(
        "Depreciación Anual (Efecto Fiscal):", 
        min_value=0.0, value=depreciacion_sugerida, step=100.0, format="%.2f",
        help="El monto de depreciación anual, necesario para calcular el ahorro en impuestos."
    )
    st.info(f"💡 Sugerencia Línea Recta: **$ {depreciacion_sugerida:,.2f}** anuales. Esto actúa como un 'escudo fiscal'.")

    st.markdown("---")
    st.subheader("2. Modelado Automático de Flujos Operacionales (Basado en Unidades)")
    st.markdown("Defina el **Modelo por Unidad** para que el software calcule automáticamente los flujos de caja por año:")

    col_unidades, col_precio, col_costo, col_crecimiento = st.columns(4)

    unidades_base = col_unidades.number_input(
        "Unidades Vendidas (Año 1):",
        min_value=1, value=10000, step=1000,
        help="Volumen de ventas estimado para el primer año."
    )
    precio_unitario = col_precio.number_input(
        "Precio de Venta Unitario ($):",
        min_value=0.01, value=50.0, step=1.0, format="%.2f",
        help="Precio de venta por cada unidad."
    )
    costo_unitario = col_costo.number_input(
        "Costo Variable Unitario ($):",
        min_value=0.01, value=10.0, step=1.0, format="%.2f",
        help="Costo directo por producir/adquirir cada unidad."
    )
    crecimiento_anual = col_crecimiento.slider(
        "Tasa de Crecimiento Anual de Unidades:",
        min_value=0.0, max_value=0.5, value=0.0, step=0.01, format="%.2f",
        help="Tasa de crecimiento de las ventas de unidades esperado cada año (ej. 0.05 para 5%)."
    )

# ----------------------------------------------------------------------
# ZONA JADER: Modelado de Entradas y Ejecución de Cálculos
# ----------------------------------------------------------------------
# --- 2. Ejecución del Modelo Analítico ---
try:
    # 2.1 Generar Flujos Operacionales AUTOMÁTICAMENTE (Ingresos y Egresos)
    ingresos, egresos = generar_flujos_operacionales(
        num_periodos, 
        unidades_base, 
        precio_unitario, 
        costo_unitario, 
        crecimiento_anual
    )
    
    # 2.2 Genera el flujo de caja neto REAL (después de impuestos y depreciación)
    flujos_netos = generar_flujo_neto(
        inversion=inversion_inicial, 
        ingresos=ingresos, 
        egresos=egresos, 
        tasa_impuesto=tasa_impuesto,
        depreciacion=depreciacion_anual
    )
    
    # 2.3 Cálculos principales
    vpn_neto = calcular_vpn(tasa_descuento, flujos_netos)
    tir_neta = calcular_tir(flujos_netos) 
    
    ir_neto = (vpn_neto + inversion_inicial) / inversion_inicial if inversion_inicial > 0 else np.nan
    payback_periodo = calcular_payback_period(flujos_netos)

    # --- 3. Presentación de Resultados y Decisión Empresarial ---
    with tab_resultados:
        st.header("💰 Criterios de Decisión Empresarial")
        st.markdown("---")
        
        # --- SECCIÓN DE DIAGNÓSTICO PARA FLUJOS NULOS O MARGINALES ---
        suma_flujos_operativos = sum(flujos_netos[1:])
        
        if inversion_inicial > 0 and abs(suma_flujos_operativos) < 0.01:
             st.error("❌ **ERROR DE MODELADO:** La suma de flujos de caja operacionales es cero.")
             st.warning(
                 "Esto significa que no hay margen operativo. **Asegúrate de que el Precio Unitario sea mayor que el Costo Unitario.**"
             )
        elif abs(vpn_neto) < 1.0 and inversion_inicial > 0:
            st.info(f"💡 **NOTA DE ANÁLISIS:** El VPN es $\\$ {vpn_neto:,.2f}$. Si es cercano a cero, tu **TIR es casi idéntica a la TMAR** ({tasa_descuento*100:,.2f} %).")
            

        with st.expander("🛠️ Mostrar Flujos de Caja NETO utilizados para el cálculo (Debugging):"):
            st.markdown("Esta es la lista exacta de `flujos_netos` que se pasa a `calcular_vpn` (incluye la Inversión en T=0).")
            flujos_formato_debug = [f"{f:,.2f}" for f in flujos_netos]
            st.code(flujos_formato_debug)
        st.markdown("---")
        
        # Uso de 4 columnas para las métricas clave
        col_vpn, col_tir, col_ir, col_payback = st.columns(4)

        # VPN Neto 
        col_vpn.metric(
            label="Valor Presente Neto (VPN)", 
            value=f"$ {vpn_neto:,.2f}", 
            delta="Criterio de Valoración Absoluta"
        )

        # TIR Neta
        tir_display = f"{tir_neta*100:,.2f} %" if not np.isnan(tir_neta) else "N/A"
        col_tir.metric(
            label="Tasa Interna de Retorno (TIR)", 
            value=tir_display,
            delta="Criterio de Eficiencia (%)"
        )
        
        # Índice de Rentabilidad (IR)
        ir_display = f"{ir_neto:,.3f}" if not np.isnan(ir_neto) else "N/A"
        col_ir.metric(
            label="Índice de Rentabilidad (IR)", 
            value=ir_display, 
            delta="Criterio de Capital Limitado"
        )
        
        # Payback Period 
        payback_display = f"{payback_periodo:,.2f} años" if not np.isnan(payback_periodo) else "Nunca se recupera"
        col_payback.metric(
            label="Periodo de Recuperación (Payback)",
            value=payback_display,
            delta="Criterio de Liquidez (Riesgo)"
        )
        
        # ----------------------------------------------------------------------
        # ZONA DANIEL: Gráficos y Visualización de Flujos
        # ----------------------------------------------------------------------
        # Veredicto de Decisión
        col_veredicto = st.columns(1)[0]
        # Usamos una tolerancia de 0.01 para evitar problemas de coma flotante en el veredicto
        if vpn_neto > 0.01 and (np.isnan(tir_neta) or tir_neta > tasa_descuento):
            resultado_decision = "🟢 PROYECTO VIABLE"
            detalle = "El proyecto maximiza la riqueza y cumple con la rentabilidad mínima."
        elif vpn_neto < -0.01:
            resultado_decision = "🔴 PROYECTO NO VIABLE"
            detalle = "El proyecto destruye valor."
        else: # VPN es cercano a cero
            resultado_decision = "🟡 PROYECTO MARGINAL"
            detalle = "La rentabilidad es igual al costo de capital o es cero."
            
        col_veredicto.info(f"**VEREDICTO DE DECISIÓN:** {resultado_decision} - {detalle}")
        
        st.markdown("---")
        
        # --- Gráfico de Acumulación de Flujos (RUTA AL PAYBACK) ---
        st.subheader("Ruta Crítica: Flujo de Caja Acumulado y Payback Period")

        flujos_acumulados = np.cumsum(flujos_netos)
        periodos = list(range(len(flujos_netos)))
        
        fig_payback = go.Figure()

        fig_payback.add_trace(go.Bar(
            x=periodos,
            y=flujos_acumulados,
            name='Flujo Acumulado Neto',
            marker_color=['red' if f < 0 else 'green' for f in flujos_acumulados]
        ))
        
        fig_payback.add_hline(y=0, line_width=2, line_dash="dash", line_color="black")

        if not np.isnan(payback_periodo):
            fig_payback.add_vline(
                x=payback_periodo, 
                line_width=3, line_dash="dot", line_color="blue",
                annotation_text=f"Payback: {payback_periodo:,.2f} años", 
                annotation_position="bottom right"
            )

        fig_payback.update_layout(
            title='Liquidez del Proyecto: Punto de Recuperación de la Inversión',
            xaxis_title='Tiempo (Años)',
            yaxis_title='Flujo de Caja Acumulado ($)',
            xaxis = dict(tickvals = periodos)
        )
        st.plotly_chart(fig_payback, use_container_width=True)
        
        st.markdown("---")
        
        # ----------------------------------------------------------------------
        # ZONA ALDAIR: Diagnóstico, Veredicto y Detalles Finales
        # ----------------------------------------------------------------------
        # --- Gráfico de Curva VPN (Análisis de Sensibilidad) ---
        st.subheader("Análisis de Sensibilidad: Curva VPN vs. TIR")
        
        tasas, vpns = generar_curva_vpn(flujos_netos, max_tasa=0.5)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=tasas * 100, 
            y=vpns, 
            mode='lines', 
            name='Curva del VPN Neto',
            line=dict(color='blue')
        ))

        if not np.isnan(tir_neta):
              fig.add_trace(go.Scatter(
                  x=[tir_neta * 100], 
                  y=[0], 
                  mode='markers', 
                  name=f'TIR ({tir_neta*100:,.2f}%)',
                  marker=dict(color='red', size=10, symbol='star')
              ))
        
        fig.add_vline(
            x=tasa_descuento * 100, 
            line_width=2, line_dash="dash", line_color="green",
            annotation_text=f"TMAR: {tasa_descuento*100:,.2f}%", 
            annotation_position="top right"
        )
        
        fig.add_hline(
            y=0, 
            line_width=1, line_dash="solid", line_color="black",
        )

        fig.update_layout(
            title="Impacto de la Tasa de Descuento sobre el VPN",
            xaxis_title="Tasa de Descuento (%)",
            yaxis_title="Valor Presente Neto (VPN)",
            hovermode="x unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # --- Detalle del Flujo de Caja Final (para exponer la matemática) ---
        with st.expander("📝 Mostrar Flujos Operacionales Detallados y Flujo Neto Final"):
            
            unidades_vendidas_anuales = [unidades_base * ((1 + crecimiento_anual) ** (t - 1)) for t in range(1, num_periodos + 1)]
            
            años = [0] + list(range(1, num_periodos + 1))
            flujos_netos_display = flujos_netos
            flujos_brutos_display = [0] + [i - e for i, e in zip(ingresos, egresos)]
            
            detalle_data = {
                'Año': años,
                'Inversión Inicial': [inversion_inicial if a == 0 else 0 for a in años],
                'Unidades Vendidas': [0] + [u for u in unidades_vendidas_anuales],
                'Ingresos Brutos ($)': [0] + ingresos,
                'Egresos Operacionales ($)': [0] + egresos,
                'Flujo Bruto (UAII) ($)': flujos_brutos_display,
                'Flujo Neto Final ($)': flujos_netos_display
            }
            
            detalle_df = pd.DataFrame(detalle_data)
            
            column_config_detail = {
                'Año': st.column_config.NumberColumn("Año"),
                'Inversión Inicial': st.column_config.NumberColumn("Inversión Inicial ($)", format="$%,.2f"),
                'Unidades Vendidas': st.column_config.NumberColumn("Unidades Vendidas", format="%,.0f"),
                'Ingresos Brutos ($)': st.column_config.NumberColumn("Ingresos Brutos ($)", format="$%,.2f"),
                'Egresos Operacionales ($)': st.column_config.NumberColumn("Egresos Operacionales ($)", format="$%,.2f"),
                'Flujo Bruto (UAII) ($)': st.column_config.NumberColumn("Flujo Bruto (UAII) ($)", format="$%,.2f"),
                'Flujo Neto Final ($)': st.column_config.NumberColumn("Flujo Neto Final ($)", format="$%,.2f"),
            }
            
            st.dataframe(detalle_df, use_container_width=True, hide_index=True, column_config=column_config_detail)


except Exception as e:
    st.error(f"Error en el cálculo. Por favor, asegúrese de que la Inversión Inicial y los parámetros de modelado sean números válidos. Detalles: {e}")