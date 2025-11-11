# utils/pobreza.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- CONFIGURACIÓN GLOBAL ---
LATAM_COUNTRIES = ['Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Cuba']

COLORES_PAISES = ['#667EEA', '#764BA2', '#F093FB', '#4ECDC4', '#FF6B6B', '#F9C74F', '#06D6A0']
# Asignar colores fijos (usa COLORES_PAISES si ya lo tienes, o crea uno)
COLOR_MAP = {country: COLORES_PAISES[i % len(COLORES_PAISES)] 
             for i, country in enumerate(LATAM_COUNTRIES)}
TEMPLATE = 'plotly_white'


def cargar_datos_pobreza():
    """
    Carga y prepara los datos de pobreza.
    
    Returns:
        pd.DataFrame: DataFrame con datos filtrados y procesados
    """
    df = pd.read_csv('./data/pobreza.csv')
    
    # Reemplazar '..' por NaN
    df = df.replace('..', float('nan'))
    
    # Filtrar países de LATAM
    df_latam = df[df['Pais'].isin(LATAM_COUNTRIES)].copy()
    
    # Convertir columnas de años a numérico
    year_columns = [col for col in df_latam.columns if col != 'Pais']
    df_latam[year_columns] = df_latam[year_columns].apply(pd.to_numeric, errors='coerce')
    
    return df_latam


def grafico_evolucion_pobreza(df_latam=None):
    """
    Genera gráfico de líneas de evolución de la tasa de pobreza (1990-2024).
    
    Args:
        df_latam (pd.DataFrame, optional): DataFrame con datos de pobreza.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de líneas
    """
    if df_latam is None:
        df_latam = cargar_datos_pobreza()
    
    year_columns = [col for col in df_latam.columns if col != 'Pais']
    
    # Transformar a formato largo
    df_melted = df_latam.melt(id_vars=['Pais'], value_vars=year_columns, 
                              var_name='Año', value_name='Tasa_Pobreza')
    
    # Convertir año a numérico
    df_melted['Año'] = pd.to_numeric(df_melted['Año'], errors='coerce')
    
    # Calcular variación interanual
    df_melted = df_melted.sort_values(['Pais', 'Año'])
    df_melted['Variacion'] = df_melted.groupby('Pais')['Tasa_Pobreza'].pct_change() * 100
    
    fig = go.Figure()
    
    # Añadir una línea por cada país
    for idx, country in enumerate(LATAM_COUNTRIES):
        country_data = df_melted[df_melted['Pais'] == country].dropna(subset=['Tasa_Pobreza'])
        
        fig.add_trace(
            go.Scatter(
                x=country_data['Año'],
                y=country_data['Tasa_Pobreza'],
                name=country,
                mode='lines+markers',
                line=dict(width=3),
                marker=dict(size=6, line=dict(width=1, color='white')),
                customdata=country_data[['Variacion']],
                hovertemplate='<b>%{fullData.name}</b><br>' +
                              'Año: %{x:.0f}<br>' +
                              'Tasa de Pobreza: %{y:.1f}%<br>' +
                              'Variación: %{customdata[0]:.1f}%' +
                              '<extra></extra>',
                marker_color=COLORES_PAISES[idx % len(COLORES_PAISES)]
            )
        )
    
    fig.update_layout(
        title='Evolución de la tasa de pobreza en América Latina (1990-2024)',
        xaxis_title='Año',
        yaxis_title='Tasa de pobreza (%)',
        legend_title='País',
        hovermode='x unified',
        template=TEMPLATE,
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=600,
        xaxis=dict(tickmode='linear', dtick=5)
    )
    
    return fig


def grafico_cambio_absoluto_pobreza(df_latam=None):
    """
    Genera gráfico de barras horizontales del cambio absoluto en la tasa de pobreza.
    
    Args:
        df_latam (pd.DataFrame, optional): DataFrame con datos de pobreza.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras horizontales
    """
    if df_latam is None:
        df_latam = cargar_datos_pobreza()
    
    year_columns = [col for col in df_latam.columns if col != 'Pais']
    
    # Obtener primer y último año con datos para cada país
    df_comparacion = []
    for country in LATAM_COUNTRIES:
        country_data = df_latam[df_latam['Pais'] == country].iloc[0]
        valores = country_data[year_columns].dropna()
        
        if len(valores) >= 2:
            primer_año = valores.index[0]
            ultimo_año = valores.index[-1]
            primer_valor = valores.iloc[0]
            ultimo_valor = valores.iloc[-1]
            cambio = ultimo_valor - primer_valor
            cambio_pct = ((ultimo_valor - primer_valor) / primer_valor) * 100
            
            df_comparacion.append({
                'Pais': country,
                'Año_inicial': primer_año,
                'Año_final': ultimo_año,
                'Pobreza_inicial': primer_valor,
                'Pobreza_final': ultimo_valor,
                'Cambio_absoluto': cambio,
                'Cambio_porcentual': cambio_pct
            })
    
    df_comp = pd.DataFrame(df_comparacion)
    df_comp_sorted = df_comp.sort_values('Cambio_absoluto')
    
    fig = go.Figure()
    
    # Colorear según mejora (negativo=verde) o empeoramiento (positivo=rojo)
    colores_cambio = ['#06D6A0' if x < 0 else '#FF6B6B' for x in df_comp_sorted['Cambio_absoluto']]
    
    fig.add_trace(go.Bar(
        y=df_comp_sorted['Pais'],
        x=df_comp_sorted['Cambio_absoluto'],
        orientation='h',
        marker_color=colores_cambio,
        text=df_comp_sorted['Cambio_absoluto'].round(1),
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>' +
                      'Cambio: %{x:.1f} puntos porcentuales<br>' +
                      '<extra></extra>'
    ))
    
    fig.update_layout(
        title='Cambio en la tasa de pobreza (puntos porcentuales)',
        xaxis_title='Cambio en puntos porcentuales',
        yaxis_title='',
        template=TEMPLATE,
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=500,
        showlegend=False
    )
    
    # Añadir línea de referencia en 0
    fig.add_vline(x=0, line_dash="dash", line_color="gray", line_width=2)
    
    return fig


def grafico_heatmap_pobreza(df_latam=None):
    """
    Genera heatmap de evolución temporal de la pobreza por país.
    
    Args:
        df_latam (pd.DataFrame, optional): DataFrame con datos de pobreza.
    
    Returns:
        plotly.graph_objects.Figure: Heatmap
    """
    if df_latam is None:
        df_latam = cargar_datos_pobreza()
    
    year_columns = [col for col in df_latam.columns if col != 'Pais']
    
    # Preparar datos para heatmap
    df_heat = df_latam.set_index('Pais')[year_columns]
    
    # Seleccionar solo años con al menos 3 países con datos
    years_with_data = df_heat.columns[df_heat.notna().sum() >= 3]
    df_heat_filtered = df_heat[years_with_data]
    
    # Ordenar países por tasa más reciente
    ultimo_año_heat = years_with_data[-1]
    df_heat_filtered = df_heat_filtered.sort_values(ultimo_año_heat, ascending=False)
    
    fig = px.imshow(
        df_heat_filtered,
        labels=dict(x="Año", y="País", color="Pobreza (%)"),
        title="Evolución temporal de la pobreza por país",
        aspect="auto",
        color_continuous_scale='RdYlGn_r',  # Rojo=alto, verde=bajo
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=11),
        height=500,
        xaxis=dict(side='bottom')
    )
    
    return fig


def grafico_variacion_acumulada_pobreza(df_latam=None):
    """
    Genera gráfico de líneas de variación porcentual acumulada respecto al año inicial.
    
    Args:
        df_latam (pd.DataFrame, optional): DataFrame con datos de pobreza.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de líneas
    """
    if df_latam is None:
        df_latam = cargar_datos_pobreza()
    
    year_columns = [col for col in df_latam.columns if col != 'Pais']
    
    # Calcular variación acumulada respecto al primer año
    df_var_acum = []
    for country in LATAM_COUNTRIES:
        country_data = df_latam[df_latam['Pais'] == country].iloc[0]
        valores = country_data[year_columns].dropna()
        
        if len(valores) > 0:
            base = valores.iloc[0]
            for año, valor in valores.items():
                cambio_acum = ((valor - base) / base) * 100
                df_var_acum.append({
                    'Pais': country,
                    'Año': float(año),
                    'Variacion_acumulada': cambio_acum
                })
    
    df_var_acum = pd.DataFrame(df_var_acum)
    
    fig = px.line(
            df_var_acum,
            x='Año',
            y='Variacion_acumulada',
            color='Pais',
            title='Variación porcentual acumulada respecto al año inicial',
            labels={
                'Variacion_acumulada': 'Variación acumulada (%)',
                'Año': 'Año',
                'Pais': 'País'
            },
            color_discrete_map=COLOR_MAP,  # ← AQUÍ SE USA EL MAPA FIJO
            category_orders={'Pais': LATAM_COUNTRIES},
            template=TEMPLATE
        )
    
    fig.update_traces(
        mode='lines+markers',
        line=dict(width=3),
        marker=dict(size=6, line=dict(width=1, color='white'))
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=600,
        hovermode='x unified',
        xaxis=dict(tickmode='linear', dtick=5)
    )
    
    # Añadir línea de referencia en 0
    fig.add_hline(y=0, line_dash="dash", line_color="gray", line_width=2)
    
    return fig


# Función auxiliar para obtener todos los gráficos
def obtener_todos_graficos_pobreza():
    """
    Genera todos los gráficos de pobreza en un solo llamado.
    Útil para optimizar la carga de datos.
    
    Returns:
        dict: Diccionario con todas las figuras
    """
    df_latam = cargar_datos_pobreza()
    
    return {
        'evolucion': grafico_evolucion_pobreza(df_latam),
        'cambio_absoluto': grafico_cambio_absoluto_pobreza(df_latam),
        'heatmap': grafico_heatmap_pobreza(df_latam),
        'variacion_acumulada': grafico_variacion_acumulada_pobreza(df_latam)
    }