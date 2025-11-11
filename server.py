# app.py - Dashboard de Indicadores Sociales de América Latina

import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc

# Importar funciones de cada módulo
from modules.graficos_urbanidad import obtener_todos_graficos_urbanidad
from modules.graficos_pobreza import obtener_todos_graficos_pobreza
from modules.graficos_particpacion import obtener_todos_graficos_educacion
from modules.graficos_mortalidad import obtener_todos_graficos_mortalidad_extendido
from modules.graficos_distribucion_ingreso import obtener_todos_graficos_ingreso
from modules.graficos_desiguldad import obtener_todos_graficos_mortalidad

# Inicializar la app con tema Bootstrap
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.LUX],  # Tema elegante
    suppress_callback_exceptions=True
)

# Colores del tema
COLORS = {
    'background': '#f8f9fa',
    'card': '#ffffff',
    'primary': '#667EEA',
    'secondary': '#764BA2',
    'accent': '#4ECDC4',
    'text': '#2d3748',
    'text_light': '#718096'
}

# =====================================================
# COMPONENTES REUTILIZABLES
# =====================================================

def create_card(title, graph_id, description=None):
    """Crea una tarjeta con un gráfico"""
    card_content = [
        dbc.CardHeader(
            html.H5(title, className="mb-0 text-primary"),
            style={'backgroundColor': COLORS['card'], 'borderBottom': f'3px solid {COLORS["primary"]}'}
        ),
        dbc.CardBody([
            html.P(description, className="text-muted mb-3") if description else None,
            dcc.Loading(
                id=f"loading-{graph_id}",
                type="default",
                children=dcc.Graph(id=graph_id, config={'displayModeBar': False})
            )
        ])
    ]
    
    return dbc.Card(
        [c for c in card_content if c is not None],
        className="shadow-sm mb-4 border-0",
        style={'borderRadius': '10px'}
    )

def create_section_header(title, icon, description):
    """Crea un encabezado de sección"""
    return html.Div([
        html.Div([
            html.I(className=f"fas fa-{icon} me-3", style={'fontSize': '2rem', 'color': COLORS['primary']}),
            html.Div([
                html.H2(title, className="mb-1", style={'fontWeight': '700'}),
                html.P(description, className="text-muted mb-0")
            ])
        ], className="d-flex align-items-center mb-4")
    ], className="mb-4 pb-3", style={'borderBottom': f'2px solid {COLORS["primary"]}'})

# =====================================================
# LAYOUT PRINCIPAL
# =====================================================

app.layout = dbc.Container([
    
    # Header principal
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H1("📊 Dashboard de Indicadores Sociales", 
                       className="display-4 mb-2",
                       style={'fontWeight': '800', 'background': f'linear-gradient(135deg, {COLORS["primary"]}, {COLORS["secondary"]})',
                              'WebkitBackgroundClip': 'text', 'WebkitTextFillColor': 'transparent'}),
                html.P("Análisis integral de desarrollo social en América Latina",
                      className="lead text-muted mb-4"),
                html.Hr(style={'borderTop': f'3px solid {COLORS["primary"]}', 'width': '100px', 'opacity': '1'})
            ], className="text-center py-5")
        ])
    ]),
    
    # Tabs principales
    dbc.Row([
        dbc.Col([
            dbc.Tabs([
                
                # ============ TAB 1: POBREZA ============
                dbc.Tab(label="💰 Pobreza", tab_id="tab-pobreza", label_style={'fontSize': '1.1rem', 'fontWeight': '600'}),
                
                # ============ TAB 2: URBANIDAD ============
                dbc.Tab(label="🏙️ Urbanización", tab_id="tab-urbanidad", label_style={'fontSize': '1.1rem', 'fontWeight': '600'}),
                
                # ============ TAB 3: EDUCACIÓN ============
                dbc.Tab(label="🎓 Educación", tab_id="tab-educacion", label_style={'fontSize': '1.1rem', 'fontWeight': '600'}),
                
                # ============ TAB 4: SALUD (MORTALIDAD EXTENDIDO) ============
                dbc.Tab(label="🏥 Salud", tab_id="tab-salud", label_style={'fontSize': '1.1rem', 'fontWeight': '600'}),
                
                # ============ TAB 5: DESIGUALDAD ============
                dbc.Tab(label="⚖️ Desigualdad", tab_id="tab-desigualdad", label_style={'fontSize': '1.1rem', 'fontWeight': '600'}),
                
                # ============ TAB 6: INGRESO ============
                dbc.Tab(label="💵 Distribución de Ingreso", tab_id="tab-ingreso", label_style={'fontSize': '1.1rem', 'fontWeight': '600'}),
                
            ], id="tabs", active_tab="tab-pobreza", className="mb-4")
        ])
    ]),
    
    # Contenido de los tabs
    html.Div(id="tab-content", className="mt-4"),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P("Dashboard de Indicadores Sociales - América Latina | Datos: Banco Mundial",
                  className="text-center text-muted",
                  style={'fontSize': '0.9rem'})
        ])
    ], className="mt-5 mb-3")
    
], fluid=True, style={'backgroundColor': COLORS['background'], 'minHeight': '100vh', 'padding': '20px'})

# =====================================================
# CONTENIDO DE CADA TAB
# =====================================================

def render_pobreza_tab():
    """Contenido del tab de Pobreza"""
    return html.Div([
        create_section_header(
            "Análisis de Pobreza",
            "chart-line",
            "Evolución histórica y tendencias de pobreza en América Latina"
        ),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Evolución Temporal de la Tasa de Pobreza",
                    "graph-pobreza-evolucion",
                    "Tendencia histórica desde 1990 hasta 2024"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Variación Porcentual Acumulada",
                    "graph-pobreza-variacion",
                    "Cambio relativo respecto al año inicial"
                )
            ], md=12, lg=6)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Cambio Absoluto en la Tasa de Pobreza",
                    "graph-pobreza-cambio",
                    "Diferencia en puntos porcentuales entre primer y último año"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Mapa de Calor - Evolución por País",
                    "graph-pobreza-heatmap",
                    "Visualización temporal de intensidad de pobreza"
                )
            ], md=12, lg=6)
        ])
    ])

def render_urbanidad_tab():
    """Contenido del tab de Urbanización"""
    return html.Div([
        create_section_header(
            "Urbanización y Saneamiento",
            "city",
            "Análisis de desarrollo urbano y acceso a servicios básicos"
        ),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Acceso a Saneamiento: Rural vs Urbano",
                    "graph-urbanidad-saneamiento",
                    "Comparación de acceso en zonas rurales y urbanas (2002 vs 2022)"
                )
            ], md=12)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Crecimiento de la Población Urbana",
                    "graph-urbanidad-crecimiento",
                    "Tasa de crecimiento anual de población urbana"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Porcentaje de Población Urbana",
                    "graph-urbanidad-porcentaje",
                    "Evolución del porcentaje de población en áreas urbanas"
                )
            ], md=12, lg=6)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Brecha Rural-Urbana en Saneamiento (2022)",
                    "graph-urbanidad-brecha",
                    "Diferencia en acceso a saneamiento entre zonas rurales y urbanas"
                )
            ], md=12)
        ])
    ])

def render_educacion_tab():
    """Contenido del tab de Educación"""
    return html.Div([
        create_section_header(
            "Indicadores Educativos",
            "graduation-cap",
            "Matrícula y acceso a educación en América Latina"
        ),
        

        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Promedio de Matrícula por Nivel (2022)",
                    "graph-educacion-promedio",
                    "Comparación regional del promedio de matrícula"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Relación: Primaria vs Secundaria",
                    "graph-educacion-scatter",
                    "Scatter plot de tasas de matrícula primaria y secundaria"
                )
            ], md=12, lg=6)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Niños Fuera de la Escuela",
                    "graph-educacion-fuera",
                    "Porcentaje de niños en edad escolar sin acceso a educación"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Mapa de Calor - Matrícula por País y Nivel",
                    "graph-educacion-heatmap",
                    "Visualización de matrícula educativa por nivel y país"
                )
            ], md=12, lg=6)
        ])
    ])

def render_salud_tab():
    """Contenido del tab de Salud (Mortalidad Extendido)"""
    return html.Div([
        create_section_header(
            "Indicadores de Salud y Mortalidad",
            "heartbeat",
            "Análisis de mortalidad y esperanza de vida en América Latina"
        ),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Evolución de Esperanza de Vida",
                    "graph-mortalidad-ext-esperanza",
                    "Tendencia histórica de esperanza de vida por país"
                )
            ], md=12)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Mortalidad por Tipo (Apilada)",
                    "graph-mortalidad-ext-apilada",
                    "Distribución de mortalidad infantil y adulta"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Relación: Mortalidad y Esperanza de Vida",
                    "graph-mortalidad-ext-relacion",
                    "Correlación entre variables de salud"
                )
            ], md=12, lg=6)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Mapa de Calor - Indicadores de Salud",
                    "graph-mortalidad-ext-heatmap",
                    "Visualización integrada de todos los indicadores de mortalidad"
                )
            ], md=12)
        ])
    ])

def render_desigualdad_tab():
    """Contenido del tab de Desigualdad"""
    return html.Div([
        create_section_header(
            "Indicadores de Desigualdad",
            "balance-scale",
            "Análisis de mortalidad y brechas de salud en América Latina"
        ),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Mortalidad en Menores de 5 Años",
                    "graph-desigualdad-menores5",
                    "Evolución de la tasa de mortalidad infantil"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Mortalidad Adulta",
                    "graph-desigualdad-adulta",
                    "Tasa de mortalidad en población adulta"
                )
            ], md=12, lg=6)
        ])
    ])

def render_ingreso_tab():
    """Contenido del tab de Distribución de Ingreso"""
    return html.Div([
        create_section_header(
            "Distribución de Ingreso",
            "money-bill-wave",
            "Análisis de quintiles de ingreso y coeficiente de Gini"
        ),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Distribución de Ingreso por Quintiles",
                    "graph-ingreso-quintiles",
                    "Participación de cada quintil en el ingreso total por país"
                )
            ], md=12)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Coeficiente de Gini y Quintil más Rico",
                    "graph-ingreso-gini",
                    "Relación entre desigualdad y concentración de riqueza"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Promedio Regional de Quintiles",
                    "graph-ingreso-promedio",
                    "Comparación del promedio de cada quintil en la región"
                )
            ], md=12, lg=6)
        ]),
        
        dbc.Row([
            dbc.Col([
                create_card(
                    "Mapa de Calor - Quintiles por País",
                    "graph-ingreso-heatmap",
                    "Distribución de ingreso visualizada por país"
                )
            ], md=12, lg=6),
            
            dbc.Col([
                create_card(
                    "Quintiles Extremos: Q1 vs Q5",
                    "graph-ingreso-extremos",
                    "Comparación entre el quintil más pobre y el más rico"
                )
            ], md=12, lg=6)
        ])
    ])

# =====================================================
# CALLBACKS
# =====================================================

@app.callback(
    Output("tab-content", "children"),
    Input("tabs", "active_tab")
)
def render_tab_content(active_tab):
    """Renderiza el contenido según el tab activo"""
    if active_tab == "tab-pobreza":
        return render_pobreza_tab()
    elif active_tab == "tab-urbanidad":
        return render_urbanidad_tab()
    elif active_tab == "tab-educacion":
        return render_educacion_tab()
    elif active_tab == "tab-salud":
        return render_salud_tab()
    elif active_tab == "tab-desigualdad":
        return render_desigualdad_tab()
    elif active_tab == "tab-ingreso":
        return render_ingreso_tab()
    return html.Div("Seleccione una pestaña")

# Callbacks para cargar gráficos de POBREZA
@app.callback(
    [Output(f"graph-pobreza-{key}", "figure") for key in ['evolucion', 'cambio', 'heatmap', 'variacion']],
    Input("tabs", "active_tab")
)
def load_pobreza_graphs(active_tab):
    if active_tab != "tab-pobreza":
        return [{}] * 4
    graficos = obtener_todos_graficos_pobreza()
    return [
        graficos['evolucion'],
        graficos['cambio_absoluto'],
        graficos['heatmap'],
        graficos['variacion_acumulada']
    ]

# Callbacks para cargar gráficos de URBANIDAD
@app.callback(
    [Output(f"graph-urbanidad-{key}", "figure") for key in ['saneamiento', 'crecimiento', 'porcentaje', 'brecha']],
    Input("tabs", "active_tab")
)
def load_urbanidad_graphs(active_tab):
    if active_tab != "tab-urbanidad":
        return [{}] * 4
    graficos = obtener_todos_graficos_urbanidad()
    return [
        graficos['saneamiento_rural_urbano'],
        graficos['crecimiento_urbano'],
        graficos['poblacion_urbana_pct'],
        graficos['brecha_saneamiento']
    ]

# Callbacks para cargar gráficos de EDUCACIÓN
@app.callback(
    [Output(f"graph-educacion-{key}", "figure") for key in [ 'scatter', 'promedio', 'heatmap', 'fuera']],
    Input("tabs", "active_tab")
)
def load_educacion_graphs(active_tab):
    if active_tab != "tab-educacion":
        return [{}] * 4
    graficos = obtener_todos_graficos_educacion()
    return [
        graficos['scatter_primaria'],
        graficos['promedio_2022'],
        graficos['heatmap'],
        graficos['fuera_escuela']
    ]

# Callbacks para cargar gráficos de SALUD (MORTALIDAD EXTENDIDO)
@app.callback(
    [Output(f"graph-mortalidad-ext-{key}", "figure") for key in ['esperanza', 'apilada', 'relacion', 'heatmap']],
    Input("tabs", "active_tab")
)
def load_mortalidad_ext_graphs(active_tab):
    if active_tab != "tab-salud":
        return [{}] * 4
    graficos = obtener_todos_graficos_mortalidad_extendido()
    return [
        graficos['evolucion_esperanza'],
        graficos['apilada'],
        graficos['relacion'],
        graficos['heatmap_indicadores']
    ]

# Callbacks para cargar gráficos de DESIGUALDAD
@app.callback(
    [Output(f"graph-desigualdad-{key}", "figure") for key in ['menores5', 'adulta']],
    Input("tabs", "active_tab")
)
def load_desigualdad_graphs(active_tab):
    if active_tab != "tab-desigualdad":
        return [{}] * 2
    graficos = obtener_todos_graficos_mortalidad()
    return [
        graficos['menores_5'],
        graficos['adulta']
    ]

# Callbacks para cargar gráficos de INGRESO
@app.callback(
    [Output(f"graph-ingreso-{key}", "figure") for key in ['quintiles', 'gini', 'promedio', 'heatmap', 'extremos']],
    Input("tabs", "active_tab")
)
def load_ingreso_graphs(active_tab):
    if active_tab != "tab-ingreso":
        return [{}] * 5
    graficos = obtener_todos_graficos_ingreso()
    return [
        graficos['quintiles'],
        graficos['gini_scatter'],
        graficos['promedio'],
        graficos['heatmap'],
        graficos['extremos']
    ]

# =====================================================
# EJECUTAR APP
# =====================================================

if __name__ == '__main__':
    app.run(debug=True, port=8050)