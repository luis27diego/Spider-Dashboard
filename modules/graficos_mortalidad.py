# utils/mortalidad_extendido.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
# Crear figura con subplots
from plotly.subplots import make_subplots
import numpy as np

# --- CONFIGURACIÓN GLOBAL ---
LATAM_COUNTRIES = ['Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Cuba', 
                   'Ecuador', 'El Salvador', 'Guatemala', 'Honduras', 'Mexico', 'Nicaragua', 
                   'Panama', 'Paraguay', 'Peru', 'Uruguay', 'Venezuela, RB']

REGIONS_FOR_COMPARISON = ['Latin America & Caribbean', 'Europe & Central Asia', 'East Asia & Pacific']

COLORES_SEXO = ['#667EEA', '#F093FB']  # Azul y rosa moderno
COLORES_APILADOS = ['#FF6B6B', '#4ECDC4', '#F9C74F']  # Rojo, turquesa, amarillo
TEMPLATE = 'plotly_white'


def cargar_datos_mortalidad_extendido():
    """
    Carga y prepara los datos de mortalidad (versión extendida con regiones).
    
    Returns:
        tuple: (df_filtered, df_latam) - DataFrames con todos los países/regiones y solo LATAM
    """
    df = pd.read_csv('./data/mortality.csv')
    
    # Reemplazar '..' por NaN
    df = df.replace('..', float('nan'))
    
    # Filtrar datos
    df_filtered = df[df['Pais'].isin(LATAM_COUNTRIES + REGIONS_FOR_COMPARISON)].copy()
    df_latam = df[df['Pais'].isin(LATAM_COUNTRIES)].copy()
    
    # Convertir todas las columnas numéricas
    numeric_cols = df_filtered.columns.drop('Pais')
    df_filtered[numeric_cols] = df_filtered[numeric_cols].apply(pd.to_numeric, errors='coerce')
    df_latam[numeric_cols] = df_latam[numeric_cols].apply(pd.to_numeric, errors='coerce')
    
    return df_filtered, df_latam

def cargar_datos_mortalidad():
    """
    Carga y prepara los datos de mortalidad.
    
    Returns:
        pd.DataFrame: DataFrame con datos filtrados y procesados
    """
    df = pd.read_csv('./data/mortalidad.csv')
    
    # Reemplazar '..' por NaN
    df = df.replace('..', float('nan'))
    
    # Filtrar datos
    df_filtered = df[df['Pais'].isin(LATAM_COUNTRIES + REGIONS_FOR_COMPARISON)].copy()
    
    # Convertir todas las columnas numéricas
    numeric_cols = df_filtered.columns.drop('Pais')
    df_filtered[numeric_cols] = df_filtered[numeric_cols].apply(pd.to_numeric, errors='coerce')
    
    return df_filtered

def grafico_evolucion_esperanza_vida_scatter(df_filtered=None):
    """
    Genera scatter plot de evolución de esperanza de vida (1990 → 2023).
    
    Args:
        df_filtered (pd.DataFrame, optional): DataFrame con datos de mortalidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de dispersión
    """
    if df_filtered is None:
        df_filtered, _ = cargar_datos_mortalidad_extendido()
    
    # Separar países de regiones
    df_plot1 = df_filtered.dropna(subset=['Life_expectancy_at_birth_1990', 
                                           'Life_expectancy_at_birth_2023',
                                           'Infant_mortality_rate_2023'])
    
    df_plot1['Tipo'] = df_plot1['Pais'].apply(
        lambda x: 'Región' if x in REGIONS_FOR_COMPARISON else 'País'
    )
    
    fig = px.scatter(
        df_plot1,
        x='Life_expectancy_at_birth_1990',
        y='Life_expectancy_at_birth_2023',
        size='Infant_mortality_rate_2023',
        color='Tipo',
        text='Pais',
        title='Evolución de la Esperanza de Vida (1990 → 2023)',
        labels={
            'Life_expectancy_at_birth_1990': 'Esperanza de vida en 1990 (años)',
            'Life_expectancy_at_birth_2023': 'Esperanza de vida en 2023 (años)',
            'Infant_mortality_rate_2023': 'Mortalidad infantil 2023'
        },
        hover_data={'Infant_mortality_rate_2023': ':.1f', 'Tipo': False},
        color_discrete_map={'País': '#667EEA', 'Región': '#FF6B6B'},
        template=TEMPLATE
    )
    
    # Añadir línea de referencia y=x (sin cambio)
    fig.add_trace(go.Scatter(
        x=[40, 90], y=[40, 90],
        mode='lines',
        line=dict(color='gray', dash='dash', width=2),
        showlegend=True,
        name='Sin cambio (y=x)'
    ))
    
    fig.update_traces(
        textposition='top center',
        textfont=dict(size=9),
        marker=dict(line=dict(width=2, color='white')),
        selector=dict(mode='markers+text')
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=600
    )
    
    return fig


def grafico_mortalidad_apilada(df_latam=None):
    """
    Genera gráfico de barras apiladas de mortalidad por edad (2023).
    
    Args:
        df_latam (pd.DataFrame, optional): DataFrame solo con países de LATAM.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras apiladas
    """
    if df_latam is None:
        _, df_latam = cargar_datos_mortalidad_extendido()
    
    # Calcular componentes para barras apiladas
    df_stack = df_latam[['Pais', 'Neonatal_mortality_rate_2023', 
                          'Infant_mortality_rate_2023', 
                          'Under_five_mortality_rate_total_2023']].dropna()
    
    # Calcular diferencias para apilar correctamente
    df_stack['Neonatal'] = df_stack['Neonatal_mortality_rate_2023']
    df_stack['Infantil_extra'] = df_stack['Infant_mortality_rate_2023'] - df_stack['Neonatal_mortality_rate_2023']
    df_stack['Menores5_extra'] = df_stack['Under_five_mortality_rate_total_2023'] - df_stack['Infant_mortality_rate_2023']
    
    # Ordenar por mortalidad total
    df_stack = df_stack.sort_values('Under_five_mortality_rate_total_2023', ascending=False)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df_stack['Pais'],
        y=df_stack['Neonatal'],
        name='Mortalidad neonatal',
        marker_color='#FF6B6B',
        hovertemplate='%{y:.1f} por 1,000<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        x=df_stack['Pais'],
        y=df_stack['Infantil_extra'],
        name='Mortalidad infantil (post-neonatal)',
        marker_color='#4ECDC4',
        hovertemplate='%{y:.1f} por 1,000<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        x=df_stack['Pais'],
        y=df_stack['Menores5_extra'],
        name='Mortalidad 1-5 años',
        marker_color='#F9C74F',
        hovertemplate='%{y:.1f} por 1,000<extra></extra>'
    ))
    
    fig.update_layout(
        barmode='stack',
        title='Composición de la mortalidad infantil por edad (2023)',
        xaxis_title='',
        yaxis_title='Tasa por 1,000 nacidos vivos',
        legend_title='Etapa',
        template=TEMPLATE,
        xaxis_tickangle=-45,
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=600,
        hovermode='x unified'
    )
    
    return fig


def grafico_relacion_mortalidad_esperanza(df_filtered=None):
    """
    Genera scatter plot de relación entre mortalidad infantil y esperanza de vida.
    
    Args:
        df_filtered (pd.DataFrame, optional): DataFrame con datos de mortalidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de dispersión con línea de tendencia
    """
    if df_filtered is None:
        df_filtered, _ = cargar_datos_mortalidad_extendido()
    
    df_plot3 = df_filtered.dropna(subset=['Infant_mortality_rate_2023', 
                                           'Life_expectancy_at_birth_2023',
                                           'Adult_mortality_rate_male_2017_22',
                                           'Adult_mortality_rate_female_2017_22'])
    
    df_plot3['Tipo'] = df_plot3['Pais'].apply(
        lambda x: 'Región' if x in REGIONS_FOR_COMPARISON else 'País'
    )
    
    # Calcular mortalidad adulta promedio para el color
    df_plot3['Mort_adulta_promedio'] = (
        df_plot3['Adult_mortality_rate_male_2017_22'] + 
        df_plot3['Adult_mortality_rate_female_2017_22']
    ) / 2
    
    fig = px.scatter(
        df_plot3,
        x='Infant_mortality_rate_2023',
        y='Life_expectancy_at_birth_2023',
        color='Mort_adulta_promedio',
        size='Adult_mortality_rate_male_2017_22',
        hover_name='Pais',
        color_continuous_scale='RdYlGn_r',
        title='Relación entre mortalidad infantil y esperanza de vida (2023)',
        labels={
            'Infant_mortality_rate_2023': 'Mortalidad infantil (por 1,000 nacidos vivos)',
            'Life_expectancy_at_birth_2023': 'Esperanza de vida (años)',
            'Mort_adulta_promedio': 'Mort. adulta promedio',
            'Adult_mortality_rate_male_2017_22': 'Mort. adulta masculina'
        },
        template=TEMPLATE
    )
    
    # Añadir línea de tendencia solo para países
    mask = df_plot3['Tipo'] == 'País'
    if mask.sum() > 1:
        z = np.polyfit(df_plot3[mask]['Infant_mortality_rate_2023'], 
                       df_plot3[mask]['Life_expectancy_at_birth_2023'], 1)
        p = np.poly1d(z)
        x_trend = np.linspace(df_plot3[mask]['Infant_mortality_rate_2023'].min(), 
                              df_plot3[mask]['Infant_mortality_rate_2023'].max(), 100)
        fig.add_trace(go.Scatter(
            x=x_trend, y=p(x_trend),
            mode='lines',
            line=dict(dash='dash', color='gray', width=2),
            showlegend=True,
            name='Tendencia'
        ))
    
    fig.update_traces(
        marker=dict(line=dict(width=2, color='white')),
        selector=dict(mode='markers')
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        height=600
    )
    
    return fig



def grafico_heatmap_indicadores(df=None):
    """
    Genera heatmap de indicadores de mortalidad por país con escalas separadas.
    Ordenados por promedio de tasas en cada grupo.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de mortalidad.
    
    Returns:
        plotly.graph_objects.Figure: Heatmap con dos escalas
    """
    if df is None:
        df = cargar_datos_mortalidad()
    
    # Seleccionar indicadores clave
    indicadores_infantil = [
        'Infant_mortality_rate_2023',
        'Under_five_mortality_rate_male_2023',
        'Under_five_mortality_rate_female_2023'
    ]
    
    indicadores_adulto = [
        'Adult_mortality_rate_male_2017_22',
        'Adult_mortality_rate_female_2017_22'
    ]
    
    df_filtrado = df[df['Pais'].isin(LATAM_COUNTRIES)].set_index('Pais')
    
    # Separar en dos dataframes
    df_infantil = df_filtrado[indicadores_infantil].dropna()
    df_adulto = df_filtrado[indicadores_adulto].dropna()
    
    # Ordenar por promedio (menor a mayor - mejores arriba)
    df_infantil['promedio'] = df_infantil.mean(axis=1)
    df_infantil = df_infantil.sort_values('promedio')
    df_infantil = df_infantil.drop('promedio', axis=1)
    
    df_adulto['promedio'] = df_adulto.mean(axis=1)
    df_adulto = df_adulto.sort_values('promedio')
    df_adulto = df_adulto.drop('promedio', axis=1)
    
    # Renombrar columnas
    df_infantil.columns = [
        'Mortalidad infantil',
        'Mort. <5 años (niños)',
        'Mort. <5 años (niñas)'
    ]
    
    df_adulto.columns = [
        'Mort. adulta (hombres)',
        'Mort. adulta (mujeres)'
    ]
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Mortalidad Infantil y Menores de 5 años', 'Mortalidad Adulta'),
        horizontal_spacing=0.15,
        column_widths=[0.55, 0.45]
    )
    
    # Heatmap mortalidad infantil (escala azules)
    fig.add_trace(
        go.Heatmap(
            z=df_infantil.values,
            x=df_infantil.columns,
            y=df_infantil.index,
            colorscale='Blues',
            colorbar=dict(
                title="Tasa<br>por 1000",
                x=0.47,
                len=0.8
            ),
            hovertemplate='<b>%{y}</b><br>%{x}<br>Tasa: %{z:.1f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    # Heatmap mortalidad adulta (escala rojos)
    fig.add_trace(
        go.Heatmap(
            z=df_adulto.values,
            x=df_adulto.columns,
            y=df_adulto.index,
            colorscale='Reds',
            colorbar=dict(
                title="Tasa<br>por 1000",
                x=1.02,
                len=0.8
            ),
            hovertemplate='<b>%{y}</b><br>%{x}<br>Tasa: %{z:.1f}<extra></extra>'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title=dict(
            text="Comparación de indicadores de mortalidad por país<br><sub>Ordenados de menor a mayor tasa promedio</sub>",
            x=0.5,
            xanchor='center',
            font=dict(size=18)
        ),
        template=TEMPLATE,
        height=600,
        showlegend=False
    )
    
    # Ajustar ejes
    fig.update_xaxes(side='bottom', tickangle=-45)
    fig.update_yaxes(tickfont=dict(size=10))
    
    return fig

# Función auxiliar para obtener todos los gráficos
def obtener_todos_graficos_mortalidad_extendido():
    """
    Genera todos los gráficos de mortalidad extendidos en un solo llamado.
    Útil para optimizar la carga de datos.
    
    Returns:
        dict: Diccionario con todas las figuras
    """
    df_filtered, df_latam = cargar_datos_mortalidad_extendido()
    
    return {
        'evolucion_esperanza': grafico_evolucion_esperanza_vida_scatter(df_filtered),
        'apilada': grafico_mortalidad_apilada(df_latam),
        'relacion': grafico_relacion_mortalidad_esperanza(df_filtered),
        'heatmap_indicadores': grafico_heatmap_indicadores(df_filtered)
    }

if __name__ == "__main__":
    # Prueba rápida de los gráficos
    figuras = obtener_todos_graficos_mortalidad_extendido()
    for nombre, fig in figuras.items():
        fig.show()