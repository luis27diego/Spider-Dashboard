# utils/ingreso.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- CONFIGURACIÓN GLOBAL ---
LATAM_COUNTRIES = ['Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Cuba', 
                   'Ecuador', 'El Salvador', 'Guatemala', 'Honduras', 'Mexico', 'Nicaragua', 
                   'Panama', 'Paraguay', 'Peru', 'Uruguay', 'Venezuela, RB']

COLORES_QUINTILES = ['#E63946', '#F77F00', '#FCBF49', '#06D6A0', '#118AB2']
COLORES_EXTREMOS = ['#E63946', '#118AB2']  # Rojo para pobres, azul para ricos
TEMPLATE = 'plotly_white'

QUINTILES = ['Lowest_20%', 'Second_20%', 'Third_20%', 'Fourth_20%', 'Highest_20%']

QUINTIL_DICT = {
    'Lowest_20%': '20% más pobre',
    'Second_20%': 'Segundo 20%',
    'Third_20%': 'Tercer 20%',
    'Fourth_20%': 'Cuarto 20%',
    'Highest_20%': '20% más rico'
}


def cargar_datos_ingreso():
    """
    Carga y prepara los datos de distribución de ingreso.
    
    Returns:
        pd.DataFrame: DataFrame con datos filtrados y procesados
    """
    df = pd.read_csv('./data/distribution_of_income.csv')
    df = df.replace('..', float('nan'))
    
    # Filtrar países de LATAM
    df = df[df['Pais'].isin(LATAM_COUNTRIES)].copy()
    
    # Limpiar nombres de columnas
    df.columns = df.columns.str.normalize('NFKD') \
                            .str.encode('ascii', errors='ignore') \
                            .str.decode('utf-8') \
                            .str.replace(' ', '_')
    
    # Convertir columnas numéricas
    numeric_columns = [col for col in df.columns if col != 'Pais']
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    return df


def grafico_quintiles_por_pais(df=None):
    """
    Genera gráfico de barras comparativas por quintiles y país.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de ingreso.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas
    """
    if df is None:
        df = cargar_datos_ingreso()
    
    df_quintiles = df[['Pais'] + QUINTILES].copy()
    df_quintiles_long = pd.melt(df_quintiles, id_vars=['Pais'], var_name='Quintil', value_name='Porcentaje')
    # Traducir quintiles
    df_quintiles_long['Quintil'] = df_quintiles_long['Quintil'].map(QUINTIL_DICT)
    
    fig = px.bar(
        df_quintiles_long, 
        x='Pais', 
        y='Porcentaje', 
        color='Quintil', 
        barmode='group',
        title='Distribución de ingreso por quintil y país',
        color_discrete_sequence=COLORES_QUINTILES,
        template=TEMPLATE
    )
    
    fig.update_layout(
        xaxis_tickangle=-45,
        title_font_size=18,
        title_x=0.5,
        font=dict(size=12),
        legend_title_text='Quintil poblacional',
        height=600,
        yaxis_title='Porcentaje del ingreso total (%)',
        xaxis_title=''
    )
    
    return fig


def grafico_gini_scatter(df=None):
    """
    Genera scatter plot de Índice de Gini vs Ingreso del 10% más rico.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de ingreso.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de dispersión con línea de tendencia
    """
    if df is None:
        df = cargar_datos_ingreso()
      
    fig = px.scatter(
        df, 
        x='Gini_Index', 
        y='Highest_10%', 
        text='Pais',
        title='Índice de Gini vs Ingreso del 10% más rico',
        labels={
            'Gini_Index': 'Índice de Gini', 
            'Highest_10%': 'Ingreso del 10% más rico (%)'
        },
        template=TEMPLATE
    )
    
    fig.update_traces(
        textposition='top center',
        marker=dict(size=14, color='#E63946', line=dict(width=2, color='white')),
        textfont=dict(size=10)
    )
    
    # Añadir línea de tendencia
    mask = ~(df['Gini_Index'].isna() | df['Highest_10%'].isna())
    if mask.sum() > 1:
        z = np.polyfit(df[mask]['Gini_Index'], df[mask]['Highest_10%'], 1)
        p = np.poly1d(z)
        x_trend = np.linspace(df[mask]['Gini_Index'].min(), df[mask]['Gini_Index'].max(), 100)
        fig.add_trace(go.Scatter(
            x=x_trend, y=p(x_trend),
            mode='lines',
            line=dict(dash='dash', color='gray', width=2),
            showlegend=True,
            name='Tendencia'
        ))
    
    fig.update_layout(
        title_font_size=18,
        title_x=0.5,
        height=600,
        font=dict(size=12)
    )
    
    return fig


def grafico_promedio_quintiles(df=None):
    """
    Genera gráfico de barras del promedio regional por quintil.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de ingreso.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras
    """
    if df is None:
        df = cargar_datos_ingreso()
    
    df_area = df[QUINTILES].mean().reset_index()
    df_area.columns = ['Quintil', 'Promedio']
    
    # Traducir quintiles
    df_area['Quintil'] = df_area['Quintil'].map(QUINTIL_DICT)
    
    fig = px.bar(
        df_area, 
        x='Quintil', 
        y='Promedio', 
        title='Promedio regional de ingreso por quintil',
        color='Quintil',
        color_discrete_sequence=COLORES_QUINTILES,
        template=TEMPLATE
    )
    
    fig.update_layout(
        showlegend=False,
        title_font_size=18,
        title_x=0.5,
        height=500,
        font=dict(size=12),
        yaxis_title='Porcentaje del ingreso total (%)',
        xaxis_title=''
    )
    
    # Añadir línea de igualdad teórica
    fig.add_hline(
        y=20, 
        line_dash="dash", 
        line_color="gray", 
        annotation_text="Distribución igualitaria (20%)", 
        annotation_position="right"
    )
    
    return fig


def grafico_heatmap_ingreso(df=None):
    """
    Genera heatmap de distribución de ingreso por país y quintil.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de ingreso.
    
    Returns:
        plotly.graph_objects.Figure: Heatmap
    """
    if df is None:
        df = cargar_datos_ingreso()
    
    df_heat = df.set_index('Pais')[QUINTILES]
    
    # Renombrar columnas
    df_heat.columns = ['Q1 (20% más pobre)', 'Q2', 'Q3', 'Q4', 'Q5 (20% más rico)']
    
    fig = px.imshow(
        df_heat,
        labels=dict(x="Quintil", y="País", color="% Ingreso"),
        title="Distribución de ingreso por país y quintil",
        aspect="auto",
        color_continuous_scale='RdYlGn_r',  # Invertido: rojo=mucho, verde=poco
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_font_size=18,
        title_x=0.5,
        height=600,
        font=dict(size=11)
    )
    
    return fig


def grafico_extremos_ingreso(df=None):
    """
    Genera gráfico de barras horizontales comparando los extremos de ingreso.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de ingreso.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras horizontales
    """
    if df is None:
        df = cargar_datos_ingreso()
    
    df_extremos = df[['Pais', 'Lowest_10%', 'Highest_10%']].copy()
    df_extremos_long = pd.melt(df_extremos, id_vars=['Pais'], var_name='Decil', value_name='Porcentaje')
    
    # Traducir deciles
    df_extremos_long['Decil'] = df_extremos_long['Decil'].map({
        'Lowest_10%': '10% más pobre',
        'Highest_10%': '10% más rico'
    })
    
    # Ordenar por la diferencia entre extremos
    df_extremos['Diferencia'] = df_extremos['Highest_10%'] - df_extremos['Lowest_10%']
    orden_paises = df_extremos.sort_values('Diferencia')['Pais'].tolist()
    df_extremos_long['Pais'] = pd.Categorical(
        df_extremos_long['Pais'], 
        categories=orden_paises, 
        ordered=True
    )
    
    fig = px.bar(
        df_extremos_long, 
        x='Porcentaje', 
        y='Pais', 
        color='Decil', 
        barmode='group', 
        orientation='h',
        title='Comparación de los extremos de ingreso por país',
        color_discrete_sequence=COLORES_EXTREMOS,
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_font_size=18,
        title_x=0.5,
        font=dict(size=11),
        height=700,
        legend_title_text='Decil poblacional',
        xaxis_title='Porcentaje del ingreso total (%)',
        yaxis_title=''
    )
    
    return fig


# Función auxiliar para obtener todos los gráficos
def obtener_todos_graficos_ingreso():
    """
    Genera todos los gráficos de distribución de ingreso en un solo llamado.
    Útil para optimizar la carga de datos.
    
    Returns:
        dict: Diccionario con todas las figuras
    """
    df = cargar_datos_ingreso()
    
    return {
        'quintiles': grafico_quintiles_por_pais(df),
        'gini_scatter': grafico_gini_scatter(df),
        'promedio': grafico_promedio_quintiles(df),
        'heatmap': grafico_heatmap_ingreso(df),
        'extremos': grafico_extremos_ingreso(df)
    }


if __name__ == "__main__":
    # Prueba rápida de los gráficos
    figuras = obtener_todos_graficos_ingreso()
    for nombre, fig in figuras.items():
        fig.show()