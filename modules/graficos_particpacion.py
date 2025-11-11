# utils/educacion.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- CONFIGURACIÓN GLOBAL ---
LATAM_COUNTRIES = ['Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Cuba', 
                   'Ecuador', 'El Salvador', 'Guatemala', 'Honduras', 'Mexico', 'Nicaragua', 
                   'Panama', 'Paraguay', 'Peru', 'Uruguay', 'Venezuela, RB']

COLORES_ANOS = ['#FF6B6B', '#4ECDC4']  # Rojo coral y turquesa
COLORES_NIVELES = ['#667EEA', '#764BA2', '#F093FB', '#4FACFE']  # Gradiente morado-azul
TEMPLATE = 'plotly_white'

NIVEL_DICT = {
    'Preprimary': 'Preprimaria', 
    'Primary': 'Primaria', 
    'Secondary': 'Secundaria', 
    'Tertiary': 'Terciaria'
}


def cargar_datos_educacion():
    """
    Carga y prepara los datos de educación.
    
    Returns:
        pd.DataFrame: DataFrame con datos filtrados y procesados
    """
    df = pd.read_csv('./data/participation_in_education.csv')
    df = df.replace('..', float('nan'))
    
    # Limpiar nombres de columnas
    df.columns = df.columns.str.normalize('NFKD') \
                            .str.encode('ascii', errors='ignore') \
                            .str.decode('utf-8') \
                            .str.replace(' ', '_') \
                            .str.replace('%', 'pct')
    
    # Filtrar países de LATAM
    df = df[df['Pais'].isin(LATAM_COUNTRIES)].copy()
    
    # Convertir columnas numéricas
    numeric_columns = [col for col in df.columns if col != 'Pais']
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    return df


def grafico_matricula_por_nivel(df=None):
    """
    Genera gráfico de barras comparativo por país y nivel educativo (2015 vs 2022).
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de educación.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras agrupadas con facetas
    """
    if df is None:
        df = cargar_datos_educacion()
    
    niveles = [
        'Preprimary_2015_pct_of_relevant_age_group', 'Preprimary_2022_pct_of_relevant_age_group',
        'Primary_2015_pct_of_relevant_age_group', 'Primary_2022_pct_of_relevant_age_group',
        'Secondary_2015_pct_of_relevant_age_group', 'Secondary_2022_pct_of_relevant_age_group',
        'Tertiary_2015_pct_of_relevant_age_group', 'Tertiary_2022_pct_of_relevant_age_group'
    ]
    
    df_barras = df[['Pais'] + niveles]
    df_barras_long = pd.melt(df_barras, id_vars=['Pais'], 
                              var_name='Nivel_Anno', value_name='Porcentaje')
    
    df_barras_long[['Nivel', 'Anno']] = df_barras_long['Nivel_Anno'].str.extract(r'([A-Za-z]+)_(\d{4})')
    
    # Traducir niveles
    df_barras_long['Nivel'] = df_barras_long['Nivel'].map(NIVEL_DICT)
    
    fig = px.bar(
        df_barras_long, 
        x='Pais', 
        y='Porcentaje', 
        color='Anno', 
        barmode='group', 
        facet_col='Nivel', 
        facet_col_wrap=2,
        title='Matrícula escolar por nivel educativo: 2015 vs 2022',
        color_discrete_sequence=COLORES_ANOS, 
        template=TEMPLATE
    )
    
    fig.update_layout(
        xaxis_tickangle=-45,
        font=dict(size=12),
        title_font_size=18,
        title_x=0.5,
        showlegend=True,
        legend_title_text='Año',
        height=700
    )
    fig.update_xaxes(title_text='')
    fig.update_yaxes(title_text='Porcentaje (%)')
    
    return fig


def grafico_scatter_primaria(df=None):
    """
    Genera scatter plot de matrícula primaria (2015 vs 2022).
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de educación.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de dispersión
    """
    if df is None:
        df = cargar_datos_educacion()
    
    fig = px.scatter(
        df, 
        x='Primary_2015_pct_of_relevant_age_group',
        y='Primary_2022_pct_of_relevant_age_group',
        text='Pais',
        title='Matrícula primaria: 2015 vs 2022',
        labels={
            'Primary_2015_pct_of_relevant_age_group': 'Matrícula 2015 (%)',
            'Primary_2022_pct_of_relevant_age_group': 'Matrícula 2022 (%)'
        },
        template=TEMPLATE
    )
    
    fig.update_traces(
        textposition='top center',
        marker=dict(size=12, color='#667EEA', line=dict(width=2, color='white')),
        textfont=dict(size=10)
    )
    
    # Añadir línea de referencia (diagonal)
    fig.add_trace(go.Scatter(
        x=[80, 110], y=[80, 110],
        mode='lines',
        line=dict(dash='dash', color='gray', width=1),
        showlegend=False,
        name='Línea de igualdad'
    ))
    
    fig.update_layout(
        title_font_size=18,
        title_x=0.5,
        height=600,
        font=dict(size=12)
    )
    
    return fig


def grafico_promedio_nivel_2022(df=None):
    """
    Genera gráfico de barras del promedio de matrícula por nivel educativo en 2022.
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de educación.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras
    """
    if df is None:
        df = cargar_datos_educacion()
    
    niveles_2022 = [
        'Preprimary_2022_pct_of_relevant_age_group',
        'Primary_2022_pct_of_relevant_age_group',
        'Secondary_2022_pct_of_relevant_age_group',
        'Tertiary_2022_pct_of_relevant_age_group'
    ]
    
    df_area = df[niveles_2022].mean().reset_index()
    df_area.columns = ['Nivel', 'Porcentaje']
    
    # Traducir niveles
    df_area['Nivel'] = df_area['Nivel'].str.replace('_2022_pct_of_relevant_age_group', '')
    df_area['Nivel'] = df_area['Nivel'].map(NIVEL_DICT)
    
    fig = px.bar(
        df_area, 
        x='Nivel', 
        y='Porcentaje', 
        title='Promedio de matrícula por nivel educativo en 2022',
        template=TEMPLATE,
        color='Nivel',
        color_discrete_sequence=COLORES_NIVELES
    )
    
    fig.update_layout(
        showlegend=False,
        title_font_size=18,
        title_x=0.5,
        height=500,
        font=dict(size=12)
    )
    fig.update_xaxes(title_text='Nivel Educativo')
    fig.update_yaxes(title_text='Porcentaje (%)')
    
    return fig


def grafico_heatmap_matricula(df=None):
    """
    Genera heatmap de matrícula por país y nivel educativo (2022).
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de educación.
    
    Returns:
        plotly.graph_objects.Figure: Heatmap
    """
    if df is None:
        df = cargar_datos_educacion()
    
    niveles_2022 = [
        'Preprimary_2022_pct_of_relevant_age_group',
        'Primary_2022_pct_of_relevant_age_group',
        'Secondary_2022_pct_of_relevant_age_group',
        'Tertiary_2022_pct_of_relevant_age_group'
    ]
    
    df_heat = df.set_index('Pais')[niveles_2022]
    
    # Renombrar columnas para el heatmap
    df_heat.columns = ['Preprimaria', 'Primaria', 'Secundaria', 'Terciaria']
    
    fig = px.imshow(
        df_heat, 
        labels=dict(x="Nivel educativo", y="País", color="Matrícula (%)"),
        title="Matrícula 2022 por país y nivel educativo",
        aspect="auto",
        color_continuous_scale='RdYlGn',
        template=TEMPLATE
    )
    
    fig.update_layout(
        title_font_size=18,
        title_x=0.5,
        height=600,
        font=dict(size=11)
    )
    
    return fig


def grafico_ninos_fuera_escuela(df=None):
    """
    Genera gráfico de barras horizontales de niños fuera de la escuela (2015 vs 2022).
    
    Args:
        df (pd.DataFrame, optional): DataFrame con datos de educación.
    
    Returns:
        plotly.graph_objects.Figure: Gráfico de barras horizontales con facetas
    """
    if df is None:
        df = cargar_datos_educacion()
    
    df_outschool = df[[
        'Pais',
        'Primary_school_age_male_2015_out_of_school',
        'Primary_school_age_male_2022_out_of_school',
        'Primary_school_age_female_2015_out_of_school',
        'Primary_school_age_female_2022_out_of_school'
    ]].copy()
    
    df_outschool_long = pd.melt(df_outschool, id_vars=['Pais'], var_name='Sexo_Ano', value_name='Cantidad')
    df_outschool_long[['Sexo', 'Ano']] = df_outschool_long['Sexo_Ano'].str.extract(r'(male|female)_(\d{4})')
    
    # Traducir sexo
    df_outschool_long['Sexo'] = df_outschool_long['Sexo'].map({'male': 'Varones', 'female': 'Mujeres'})
    
    fig = px.bar(
        df_outschool_long, 
        x='Cantidad', 
        y='Pais', 
        color='Ano', 
        barmode='group', 
        orientation='h',
        facet_col='Sexo', 
        title='Niños en edad escolar fuera de la escuela (2015 vs 2022)',
        color_discrete_sequence=COLORES_ANOS,
        template=TEMPLATE
    )
    
    fig.update_layout(
        xaxis_tickangle=0,
        title_font_size=18,
        title_x=0.5,
        font=dict(size=11),
        height=700,
        legend_title_text='Año'
    )
    fig.update_xaxes(title_text='Cantidad de niños')
    fig.update_yaxes(title_text='')
    
    return fig


# Función auxiliar para obtener todos los gráficos
def obtener_todos_graficos_educacion():
    """
    Genera todos los gráficos de educación en un solo llamado.
    Útil para optimizar la carga de datos.
    
    Returns:
        dict: Diccionario con todas las figuras
    """
    df = cargar_datos_educacion()
    
    return {
        'scatter_primaria': grafico_scatter_primaria(df),
        'promedio_2022': grafico_promedio_nivel_2022(df),
        'heatmap': grafico_heatmap_matricula(df),
        'fuera_escuela': grafico_ninos_fuera_escuela(df)
    }