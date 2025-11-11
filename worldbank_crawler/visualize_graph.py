"""
Script para visualizar el grafo del World Bank usando NetworkX y Matplotlib
Instalar dependencias: pip install networkx matplotlib pandas
"""

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import json

def load_graph(nodes_file='graph_nodes.csv', edges_file='graph_edges.csv'):
    """Carga el grafo desde los archivos CSV"""
    
    # Leer nodos y edges
    nodes_df = pd.read_csv(nodes_file)
    edges_df = pd.read_csv(edges_file)
    
    # Crear grafo dirigido
    G = nx.DiGraph()
    
    # Agregar nodos
    for _, row in nodes_df.iterrows():
        props = json.loads(row['properties']) if pd.notna(row['properties']) else {}
        G.add_node(
            row['node_id'],
            node_type=row['node_type'],
            label=row['label'],
            **props
        )
    
    # Agregar edges
    for _, row in edges_df.iterrows():
        props = json.loads(row['properties']) if pd.notna(row['properties']) else {}
        G.add_edge(
            row['source_id'],
            row['target_id'],
            relationship_type=row['relationship_type'],
            **props
        )
    
    return G

def create_simplified_graph(G, include_indicators=False):
    """Crea una versión simplificada del grafo (solo Sections y Tables)"""
    G_simple = nx.DiGraph()
    
    # Solo copiar nodos de tipo Section y Table
    for node in G.nodes():
        node_type = G.nodes[node].get('node_type')
        if node_type in ['Section', 'Table'] or (include_indicators and node_type == 'Indicator'):
            G_simple.add_node(node, **G.nodes[node])
    
    # Solo copiar edges entre estos nodos
    for u, v, data in G.edges(data=True):
        if u in G_simple.nodes() and v in G_simple.nodes():
            G_simple.add_edge(u, v, **data)
    
    return G_simple

def visualize_hierarchical(G, figsize=(24, 16)):
    """Visualización JERÁRQUICA - La mejor para este tipo de grafo"""
    
    # Definir colores por tipo de nodo
    color_map = {
        'Section': '#FF6B6B',      # Rojo
        'Table': '#4ECDC4',        # Turquesa
        'Indicator': '#95E1D3'     # Verde claro
    }
    
    # Asignar colores y tamaños
    node_colors = [
        color_map.get(G.nodes[node].get('node_type', 'Unknown'), '#CCCCCC') 
        for node in G.nodes()
    ]
    
    size_map = {'Section': 4000, 'Table': 2000, 'Indicator': 800}
    node_sizes = [
        size_map.get(G.nodes[node].get('node_type', 'Unknown'), 1000)
        for node in G.nodes()
    ]
    
    plt.figure(figsize=figsize)
    
    # Usar multipartite_layout para estructura jerárquica
    # Asignar niveles: Section=0, Table=1, Indicator=2
    subset_dict = {}
    for node in G.nodes():
        node_type = G.nodes[node].get('node_type')
        if node_type == 'Section':
            subset_dict[node] = 0
        elif node_type == 'Table':
            subset_dict[node] = 1
        elif node_type == 'Indicator':
            subset_dict[node] = 2
    
    # Setear el atributo subset
    nx.set_node_attributes(G, subset_dict, 'subset')
    
    # Crear layout jerárquico
    pos = nx.multipartite_layout(G, subset_key='subset', align='horizontal', scale=5)
    
    # Dibujar nodos
    nx.draw_networkx_nodes(
        G, pos,
        node_color=node_colors,
        node_size=node_sizes,
        alpha=0.8,
        linewidths=2,
        edgecolors='white'
    )
    
    # Dibujar edges
    nx.draw_networkx_edges(
        G, pos,
        edge_color='gray',
        arrows=True,
        arrowsize=15,
        alpha=0.3,
        width=1,
        connectionstyle='arc3,rad=0.1'
    )
    
    # Dibujar labels solo para Sections
    section_labels = {
        node: G.nodes[node].get('label', node)
        for node in G.nodes()
        if G.nodes[node].get('node_type') == 'Section'
    }
    
    nx.draw_networkx_labels(
        G, pos,
        section_labels,
        font_size=14,
        font_weight='bold',
        font_color='white',
        bbox=dict(boxstyle='round,pad=0.3', facecolor=color_map['Section'], alpha=0.8)
    )
    
    # Leyenda
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=color, 
                   markersize=15, label=f"{node_type} ({sum(1 for n in G.nodes() if G.nodes[n].get('node_type')==node_type)})")
        for node_type, color in color_map.items()
    ]
    plt.legend(handles=legend_elements, loc='upper left', fontsize=14, framealpha=0.9)
    
    plt.title("World Bank WDI - Hierarchical Graph Structure", 
              fontsize=24, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    
    return plt

def visualize_sections_only(G, figsize=(16, 12)):
    """Visualización SIMPLE - Solo Sections y sus conexiones con Tables (sin mostrar indicadores)"""
    
    G_simple = create_simplified_graph(G, include_indicators=False)
    
    color_map = {
        'Section': '#FF6B6B',
        'Table': '#4ECDC4',
    }
    
    node_colors = [
        color_map.get(G_simple.nodes[node].get('node_type', 'Unknown'), '#CCCCCC') 
        for node in G_simple.nodes()
    ]
    
    size_map = {'Section': 5000, 'Table': 1500}
    node_sizes = [
        size_map.get(G_simple.nodes[node].get('node_type', 'Unknown'), 1000)
        for node in G_simple.nodes()
    ]
    
    plt.figure(figsize=figsize)
    
    # Layout radial centrado en las secciones
    pos = nx.spring_layout(G_simple, k=2, iterations=100, seed=42)
    
    # Dibujar
    nx.draw_networkx_nodes(
        G_simple, pos,
        node_color=node_colors,
        node_size=node_sizes,
        alpha=0.8,
        linewidths=3,
        edgecolors='white'
    )
    
    nx.draw_networkx_edges(
        G_simple, pos,
        edge_color='gray',
        arrows=True,
        arrowsize=20,
        alpha=0.4,
        width=2
    )
    
    # Labels para todos
    labels = {}
    for node in G_simple.nodes():
        label = G_simple.nodes[node].get('label', node)
        node_type = G_simple.nodes[node].get('node_type')
        if node_type == 'Section':
            labels[node] = label
        elif node_type == 'Table':
            labels[node] = label[:25] + '...' if len(label) > 25 else label
    
    nx.draw_networkx_labels(
        G_simple, pos,
        labels,
        font_size=9,
        font_weight='bold'
    )
    
    # Leyenda
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=color, 
                   markersize=15, label=f"{node_type} ({sum(1 for n in G_simple.nodes() if G_simple.nodes[n].get('node_type')==node_type)})")
        for node_type, color in color_map.items()
    ]
    plt.legend(handles=legend_elements, loc='upper left', fontsize=12)
    
    plt.title("World Bank WDI - Sections and Tables", 
              fontsize=20, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()
    
    return plt

def visualize_by_section(G, section_id, figsize=(16, 12)):
    """Visualización ENFOCADA - Solo una sección específica y sus tablas/indicadores"""
    
    section_node = f"section_{section_id}"
    
    # Crear subgrafo con solo los descendientes de esta sección
    nodes_to_include = {section_node}
    
    # Agregar todas las tablas de esta sección
    for neighbor in G.neighbors(section_node):
        nodes_to_include.add(neighbor)
        # Agregar indicadores de cada tabla
        for indicator in G.neighbors(neighbor):
            nodes_to_include.add(indicator)
    
    G_sub = G.subgraph(nodes_to_include).copy()
    
    color_map = {
        'Section': '#FF6B6B',
        'Table': '#4ECDC4',
        'Indicator': '#95E1D3'
    }
    
    node_colors = [
        color_map.get(G_sub.nodes[node].get('node_type', 'Unknown'), '#CCCCCC') 
        for node in G_sub.nodes()
    ]
    
    size_map = {'Section': 6000, 'Table': 3000, 'Indicator': 1000}
    node_sizes = [
        size_map.get(G_sub.nodes[node].get('node_type', 'Unknown'), 1000)
        for node in G_sub.nodes()
    ]
    
    plt.figure(figsize=figsize)
    
    # Layout radial
    pos = nx.spring_layout(G_sub, k=3, iterations=100, seed=42)
    
    # Dibujar
    nx.draw_networkx_nodes(
        G_sub, pos,
        node_color=node_colors,
        node_size=node_sizes,
        alpha=0.8,
        linewidths=2,
        edgecolors='white'
    )
    
    nx.draw_networkx_edges(
        G_sub, pos,
        edge_color='gray',
        arrows=True,
        arrowsize=20,
        alpha=0.5,
        width=2
    )
    
    # Labels
    labels = {node: G_sub.nodes[node].get('label', node)[:30] for node in G_sub.nodes()}
    
    nx.draw_networkx_labels(
        G_sub, pos,
        labels,
        font_size=10,
        font_weight='bold'
    )
    
    section_name = G.nodes[section_node].get('label', f'Section {section_id}')
    plt.title(f"Section: {section_name}", fontsize=20, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()
    
    return plt

def print_graph_stats(G):
    """Imprime estadísticas del grafo"""
    print("\n=== GRAPH STATISTICS ===")
    print(f"Total nodes: {G.number_of_nodes()}")
    print(f"Total edges: {G.number_of_edges()}")
    
    # Contar por tipo
    node_types = {}
    for node in G.nodes():
        node_type = G.nodes[node].get('node_type', 'Unknown')
        node_types[node_type] = node_types.get(node_type, 0) + 1
    
    print("\nNodes by type:")
    for node_type, count in node_types.items():
        print(f"  {node_type}: {count}")
    
    # Contar relaciones por tipo
    edge_types = {}
    for u, v, data in G.edges(data=True):
        rel_type = data.get('relationship_type', 'Unknown')
        edge_types[rel_type] = edge_types.get(rel_type, 0) + 1
    
    print("\nEdges by relationship type:")
    for rel_type, count in edge_types.items():
        print(f"  {rel_type}: {count}")

def export_to_gephi(G, filename='graph_for_gephi.gexf'):
    """Exporta el grafo en formato GEXF para Gephi"""
    nx.write_gexf(G, filename)
    print(f"\nGraph exported to {filename} (compatible with Gephi)")

if __name__ == "__main__":
    import sys
    
    print("Loading graph from CSV files...")
    G = load_graph()
    
    # Mostrar estadísticas
    print_graph_stats(G)
    
    # Menú de opciones
    print("\n=== VISUALIZATION OPTIONS ===")
    print("1. Hierarchical view (recommended for full graph)")
    print("2. Sections and Tables only (cleaner, no indicators)")
    print("3. Focus on specific section")
    print("4. Export to Gephi format")
    print("5. All visualizations")
    
    choice = input("\nSelect option (1-5): ").strip()
    
    if choice == '1':
        print("\nGenerating hierarchical visualization...")
        plt = visualize_hierarchical(G)
        plt.savefig('worldbank_graph_hierarchical.png', dpi=300, bbox_inches='tight')
        print("Saved: worldbank_graph_hierarchical.png")
        plt.show()
    
    elif choice == '2':
        print("\nGenerating simplified visualization...")
        plt = visualize_sections_only(G)
        plt.savefig('worldbank_graph_simple.png', dpi=300, bbox_inches='tight')
        print("Saved: worldbank_graph_simple.png")
        plt.show()
    
    elif choice == '3':
        print("\nAvailable sections:")
        sections = [(node, G.nodes[node].get('label')) 
                   for node in G.nodes() 
                   if G.nodes[node].get('node_type') == 'Section']
        for node, label in sections:
            section_id = node.split('_')[1]
            print(f"  {section_id}: {label}")
        
        section_id = input("\nEnter section ID: ").strip()
        print(f"\nGenerating visualization for section {section_id}...")
        plt = visualize_by_section(G, section_id)
        plt.savefig(f'worldbank_graph_section_{section_id}.png', dpi=300, bbox_inches='tight')
        print(f"Saved: worldbank_graph_section_{section_id}.png")
        plt.show()
    
    elif choice == '4':
        export_to_gephi(G)
        print("You can now open this file in Gephi for interactive exploration!")
    
    elif choice == '5':
        print("\nGenerating all visualizations...")
        
        # 1. Hierarchical
        plt1 = visualize_hierarchical(G)
        plt1.savefig('worldbank_graph_hierarchical.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: worldbank_graph_hierarchical.png")
        plt1.close()
        
        # 2. Simple
        plt2 = visualize_sections_only(G)
        plt2.savefig('worldbank_graph_simple.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: worldbank_graph_simple.png")
        plt2.close()
        
        # 3. Each section
        sections = [(node.split('_')[1], G.nodes[node].get('label')) 
                   for node in G.nodes() 
                   if G.nodes[node].get('node_type') == 'Section']
        
        for section_id, label in sections:
            plt3 = visualize_by_section(G, section_id)
            plt3.savefig(f'worldbank_section_{section_id}.png', dpi=150, bbox_inches='tight')
            print(f"✓ Saved: worldbank_section_{section_id}.png ({label})")
            plt3.close()
        
        # 4. Gephi
        export_to_gephi(G)
        
        print("\n✅ All visualizations generated!")
    
    else:
        print("Invalid option!")