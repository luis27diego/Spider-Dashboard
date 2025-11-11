# utils/mortalidad.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- CONFIGURACIÓN GLOBAL ---
LATAM_COUNTRIES = ['Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Cuba', 
                   'Ecuador', 'El Salvador', 'Guatemala', 'Honduras', 'Mexico', 'Nicaragua', 
                   'Panama', 'Paraguay', 'Peru', 'Uruguay', 'Venezuela, RB']

REGIONS_FOR_COMPARISON = ['Latin America & Caribbean', 'Europe & Central Asia', 'East Asia & Pacific']

COLORES_SEXO = ['#667EEA', '#F093FB']  # Azul y rosa moderno
COLORES_CAMBIO = ['#FF6B6B', '#4ECDC4']  # Rojo coral y turquesa
TEMPLATE = 'plotly_white'


def cargar_datos_mortalidad():
    """
    Carga y prepara los datos de mortalidad.
    
    Returns:
        pd.DataFrame: DataFrame con datos filtrados y procesados
    """
    df = pd.read_csv('./data/mortality.csv')
    
    # Reemplazar '..' por NaN
    df = df.replace('..', float('nan'))
    
    # Filtrar datos
    df_filtered = df[df['Pais'].isin(LATAM_COUNTRIES + REGIONS_FOR_COMPARISON)].copy()
    
    # Convertir todas las columnas numéricas
    numeric_cols = df_filtered.columns.drop('Pais')
    df_filtered[numeric_cols] = df_filtered[numeric_cols].apply(pd.to_numeric, errors='coerce')
    
    return df_filtered


def grafico_mortalidad_menores5(df=None):
    """
    Genera gráfico de mortalidad de menores de 5 años por sexo (2023).
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de mortalidad. 
                                     Si es None, carga los datos automáticamente.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas
    """
    if df is None:
        df = cargar_datos_mortalidad()
    
    df_infant = df.melt(
        id_vars="Pais",
        value_vars=["Under_five_mortality_rate_male_2023", "Under_five_mortality_rate_female_2023"],
        var_name="Sexo",
        value_name="Mortalidad_menores_5"
    )
    
    # Limpiar nombres
    df_infant["Sexo"] = df_infant["Sexo"].replace({
        "Under_five_mortality_rate_male_2023": "Niños",
        "Under_five_mortality_rate_female_2023": "Niñas"
    })
    
    # Ordenar por mortalidad promedio
    orden_paises = df.set_index('Pais')[[
        "Under_five_mortality_rate_male_2023", 
        "Under_five_mortality_rate_female_2023"
    ]].mean(axis=1).sort_values(ascending=False).index.tolist()
    
    df_infant['Pais'] = pd.Categorical(df_infant['Pais'], categories=orden_paises, ordered=True)
    
    fig = px.bar(
        df_infant.sort_values('Pais'),
        x="Pais",
        y="Mortalidad_menores_5",
        color="Sexo",
        barmode="group",
        title="Mortalidad de menores de 5 años por sexo (2023)",
        labels={
            "Mortalidad_menores_5": "Tasa por 1,000 nacidos vivos",
            "Pais": ""
        },
        color_discrete_sequence=COLORES_SEXO,
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        xaxis_tickangle=-45,
        legend_title_text='Sexo',
        height=600,
        hovermode='x unified'
    )
    
    return fig


def grafico_mortalidad_adulta(df=None):
    """
    Genera gráfico de mortalidad adulta por sexo (2017-22).
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de mortalidad.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas
    """
    if df is None:
        df = cargar_datos_mortalidad()
    
    df_adult = df.melt(
        id_vars="Pais",
        value_vars=["Adult_mortality_rate_male_2017_22", "Adult_mortality_rate_female_2017_22"],
        var_name="Sexo",
        value_name="Mortalidad_adulta"
    )
    
    # Limpiar nombres
    df_adult["Sexo"] = df_adult["Sexo"].replace({
        "Adult_mortality_rate_male_2017_22": "Hombres",
        "Adult_mortality_rate_female_2017_22": "Mujeres"
    })
    
    # Ordenar por mortalidad promedio
    orden_paises_adult = df.set_index('Pais')[[
        "Adult_mortality_rate_male_2017_22", 
        "Adult_mortality_rate_female_2017_22"
    ]].mean(axis=1).sort_values(ascending=False).index.tolist()
    
    df_adult['Pais'] = pd.Categorical(df_adult['Pais'], categories=orden_paises_adult, ordered=True)
    
    fig = px.bar(
        df_adult.sort_values('Pais'),
        x="Pais",
        y="Mortalidad_adulta",
        color="Sexo",
        barmode="group",
        title="Mortalidad adulta por sexo (2017–22)",
        labels={
            "Mortalidad_adulta": "Tasa por 1,000 habitantes (15–60 años)",
            "Pais": ""
        },
        color_discrete_sequence=COLORES_SEXO,
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_x=0.5,
        title_font_size=18,
        font=dict(size=12),
        xaxis_tickangle=-45,
        legend_title_text='Sexo',
        height=600,
        hovermode='x unified'
    )
    
    return fig



# Función auxiliar para obtener todos los gráficos
def obtener_todos_graficos_mortalidad():
    """
    Genera todos los gráficos de mortalidad en un solo llamado.
    Útil para optimizar la carga de datos.
    
    Returns:
        dict: Diccionario con todas las figuras
    """
    df = cargar_datos_mortalidad()
    
    return {
        'menores_5': grafico_mortalidad_menores5(df),
        'adulta': grafico_mortalidad_adulta(df),
    }

if __name__ == "__main__":
    # Prueba rápida de los gráficos
    figuras = obtener_todos_graficos_mortalidad()
    for nombre, fig in figuras.items():
        fig.show()