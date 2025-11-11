# utils/urbanidad.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- CONFIGURACIÓN GLOBAL ---
LATAM_COUNTRIES = ['Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Cuba', 
                   'Ecuador', 'El Salvador', 'Guatemala', 'Honduras', 'Mexico', 'Nicaragua', 
                   'Panama', 'Paraguay', 'Peru', 'Uruguay', 'Venezuela, RB']

REGIONS_FOR_COMPARISON = ['Latin America & Caribbean', 'Europe & Central Asia', 'East Asia & Pacific']

COLORES_ANOS = ['#FF6B6B', '#4ECDC4']  # Rojo coral y turquesa
COLORES_ZONA = ['#F9C74F', '#667EEA']  # Amarillo y azul (rural y urbano)
TEMPLATE = 'plotly_white'


def cargar_datos_urbanidad():
    """
    Carga y prepara los datos de urbanidad.
    
    Returns:
        pd.DataFrame: DataFrame con datos filtrados y procesados
    """
    df = pd.read_csv('./data/urbanization.csv')
    
    # Reemplazar '..' por NaN
    df = df.replace('..', float('nan'))
    
    # Filtrar datos
    df_filtered = df[df['Pais'].isin(LATAM_COUNTRIES + REGIONS_FOR_COMPARISON)].copy()
    
    # Convertir todas las columnas numéricas
    numeric_cols = df_filtered.columns.drop('Pais')
    df_filtered[numeric_cols] = df_filtered[numeric_cols].apply(pd.to_numeric, errors='coerce')
    
    return df_filtered


def grafico_saneamiento_rural_urbano(df_filtered=None):
    """
    Genera gráfico de barras agrupadas: Acceso a saneamiento Rural vs Urbano (2002 vs 2022).
    
    Args:
        df_filtered (pd.DataFrame, optional): DataFrame con datos de urbanidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas
    """
    if df_filtered is None:
        df_filtered = cargar_datos_urbanidad()
    
    cols_sanitation = ['Sanitation_Rural_2002', 'Sanitation_Rural_2022', 
                       'Sanitation_Urban_2002', 'Sanitation_Urban_2022']
    
    df_sanitation = df_filtered[['Pais'] + cols_sanitation].dropna()
    
    # Transformar a formato largo
    df_long_san = df_sanitation.melt(
        id_vars='Pais',
        value_vars=cols_sanitation,
        var_name='Categoria',
        value_name='Acceso_Saneamiento'
    )
    
    # Extraer año y zona
    df_long_san['Año'] = df_long_san['Categoria'].str.extract(r'(\d{4})')[0]
    df_long_san['Zona'] = df_long_san['Categoria'].apply(lambda x: 'Rural' if 'Rural' in x else 'Urbana')
    
    # Ordenar por acceso en 2022 urbano
    orden_paises = df_sanitation.sort_values('Sanitation_Urban_2022', ascending=False)['Pais'].tolist()
    df_long_san['Pais'] = pd.Categorical(df_long_san['Pais'], categories=orden_paises, ordered=True)
    
    fig = px.bar(
        df_long_san.sort_values('Pais'),
        x='Pais',
        y='Acceso_Saneamiento',
        color='Zona',
        barmode='group',
        facet_col='Año',
        category_orders={'Año': ['2002', '2022']},
        color_discrete_sequence=COLORES_ZONA,
        title='Acceso a saneamiento: Rural vs Urbano (2002 vs 2022)',
        labels={
            'Acceso_Saneamiento': 'Población con acceso (%)',
            'Pais': ''
        },
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        xaxis_tickangle=-45,
        height=600,
        legend_title_text='Zona'
    )
    
    fig.update_xaxes(title_text='')
    
    return fig


def grafico_crecimiento_urbano(df_filtered=None):
    """
    Genera gráfico de barras agrupadas: Crecimiento urbano 2002 vs 2022.
    
    Args:
        df_filtered (pd.DataFrame, optional): DataFrame con datos de urbanidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas
    """
    if df_filtered is None:
        df_filtered = cargar_datos_urbanidad()
    
    df_growth = df_filtered[['Pais', 'UrbanPop_growth_2002', 'UrbanPop_growth_2022']].dropna()
    
    # Transformar a formato largo
    df_long_growth = df_growth.melt(
        id_vars='Pais',
        value_vars=['UrbanPop_growth_2002', 'UrbanPop_growth_2022'],
        var_name='Año',
        value_name='Crecimiento_Urbano'
    )
    
    # Extraer año
    df_long_growth['Año'] = df_long_growth['Año'].str.extract(r'(\d{4})')[0]
    
    # Ordenar por crecimiento 2022
    orden_growth = df_growth.sort_values('UrbanPop_growth_2022', ascending=False)['Pais'].tolist()
    df_long_growth['Pais'] = pd.Categorical(df_long_growth['Pais'], categories=orden_growth, ordered=True)
    
    fig = px.bar(
        df_long_growth.sort_values('Pais'),
        x='Pais',
        y='Crecimiento_Urbano',
        color='Año',
        barmode='group',
        color_discrete_sequence=COLORES_ANOS,
        title='Crecimiento de la población urbana: 2002 vs 2022',
        labels={
            'Crecimiento_Urbano': 'Crecimiento anual (%)',
            'Pais': ''
        },
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        xaxis_tickangle=-45,
        height=600,
        hovermode='x unified',
        legend_title_text='Año'
    )
    
    return fig


def grafico_poblacion_urbana_porcentaje(df_filtered=None):
    """
    Genera gráfico de barras agrupadas: Evolución de la población urbana (% del total).
    
    Args:
        df_filtered (pd.DataFrame, optional): DataFrame con datos de urbanidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas
    """
    if df_filtered is None:
        df_filtered = cargar_datos_urbanidad()
    
    df_urban_pct = df_filtered[['Pais', 'UrbanPop_pctTotal_2002', 'UrbanPop_pctTotal_2022']].dropna()
    
    # Transformar a formato largo
    df_long_urban = df_urban_pct.melt(
        id_vars='Pais',
        var_name='Año',
        value_name='Pct_Urbano'
    )
    
    # Extraer año
    df_long_urban['Año'] = df_long_urban['Año'].str.extract(r'(\d{4})')[0]
    
    # Separar países de regiones
    df_long_urban['Tipo'] = df_long_urban['Pais'].apply(
        lambda x: 'Región' if x in REGIONS_FOR_COMPARISON else 'País'
    )
    
    # Ordenar por % urbano 2022
    orden_urban = df_urban_pct.sort_values('UrbanPop_pctTotal_2022', ascending=False)['Pais'].tolist()
    df_long_urban['Pais'] = pd.Categorical(df_long_urban['Pais'], categories=orden_urban, ordered=True)
    
    fig = px.bar(
        df_long_urban[df_long_urban['Tipo'] == 'País'].sort_values('Pais'),
        x='Pais',
        y='Pct_Urbano',
        color='Año',
        barmode='group',
        color_discrete_sequence=COLORES_ANOS,
        title='Porcentaje de población urbana: 2002 vs 2022',
        labels={
            'Pct_Urbano': 'Población urbana (% del total)',
            'Pais': ''
        },
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        xaxis_tickangle=-45,
        height=600,
        hovermode='x unified',
        legend_title_text='Año'
    )
    
    return fig


def grafico_brecha_saneamiento(df_filtered=None):
    """
    Genera gráfico de barras horizontales: Brecha rural-urbana en saneamiento (2022).
    
    Args:
        df_filtered (pd.DataFrame, optional): DataFrame con datos de urbanidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras horizontales
    """
    if df_filtered is None:
        df_filtered = cargar_datos_urbanidad()
    
    df_brecha = df_filtered[['Pais', 'Sanitation_Rural_2022', 'Sanitation_Urban_2022']].dropna()
    df_brecha['Brecha'] = df_brecha['Sanitation_Urban_2022'] - df_brecha['Sanitation_Rural_2022']
    
    # Solo países de LATAM
    df_brecha = df_brecha[df_brecha['Pais'].isin(LATAM_COUNTRIES)]
    df_brecha = df_brecha.sort_values('Brecha', ascending=False)
    
    fig = go.Figure()
    
    # Colorear según tamaño de brecha
    colores_brecha = ['#FF6B6B' if x > 20 else '#F9C74F' if x > 10 else '#06D6A0' 
                      for x in df_brecha['Brecha']]
    
    fig.add_trace(go.Bar(
        y=df_brecha['Pais'],
        x=df_brecha['Brecha'],
        orientation='h',
        marker_color=colores_brecha,
        text=df_brecha['Brecha'].round(1),
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>' +
                      'Brecha: %{x:.1f} puntos porcentuales<br>' +
                      'Rural: %{customdata[0]:.1f}%<br>' +
                      'Urbano: %{customdata[1]:.1f}%<br>' +
                      '<extra></extra>',
        customdata=df_brecha[['Sanitation_Rural_2022', 'Sanitation_Urban_2022']].values
    ))
    
    fig.update_layout(
        title='Brecha de acceso a saneamiento Rural-Urbano (2022)',
        xaxis_title='Diferencia en puntos porcentuales (Urbano - Rural)',
        yaxis_title='',
        template=TEMPLATE,
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=600,
        showlegend=False
    )
    
    # Añadir anotaciones de referencia
    fig.add_annotation(
        x=30, y=len(df_brecha)-1,
        text="Brecha alta (>20pp)",
        showarrow=False,
        font=dict(color='#FF6B6B', size=10),
        bgcolor='white'
    )
    
    return fig


def obtener_todos_graficos_urbanidad():
    """
    Genera todos los gráficos de urbanidad en un solo llamado.
    Útil para optimizar la carga de datos.
    
    Returns:
        dict: Diccionario con todas las figuras
    """
    df_filtered = cargar_datos_urbanidad()
    
    return {
        'saneamiento_rural_urbano': grafico_saneamiento_rural_urbano(df_filtered),
        'crecimiento_urbano': grafico_crecimiento_urbano(df_filtered),
        'poblacion_urbana_pct': grafico_poblacion_urbana_porcentaje(df_filtered),
        'brecha_saneamiento': grafico_brecha_saneamiento(df_filtered)
    }

if __name__ == "__main__":
    # Prueba rápida de los gráficos
    figuras = obtener_todos_graficos_urbanidad()
    for nombre, fig in figuras.items():
        fig.show()