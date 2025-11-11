import json
from datetime import datetime
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ========================
# 1. CARGAR Y CONSTRUIR GRAFO (igual que antes)
# ========================
nodes = pd.read_csv("graph_nodes.csv")
edges = pd.read_csv("graph_edges.csv")

def extraer_url(props):
    try: return props.split('"url": "')[1].split('"')[0]
    except: return ""

nodes['url'] = nodes['properties'].apply(extraer_url)

G = nx.DiGraph()
for _, row in nodes.iterrows():
    G.add_node(row['node_id'], label=row['label'], type=row['node_type'], url=row['url'] if row['node_type']=='Table' else "")

for _, row in edges.iterrows():
    G.add_edge(row['source_id'], row['target_id'], relationship="CONTAINS", weight=1.0)

# TF-IDF para tablas
tablas = nodes[nodes['node_type'] == 'Table']
vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
tfidf_matrix = vectorizer.fit_transform(tablas['label'])
tabla_ids = tablas['node_id'].tolist()

# Añadir aristas SIMILAR entre tablas
for i in range(len(tabla_ids)):
    for j in range(i+1, len(tabla_ids)):
        sim = cosine_similarity(tfidf_matrix[i], tfidf_matrix[j])[0][0]
        if sim > 0.25:
            id1, id2 = tabla_ids[i], tabla_ids[j]
            G.add_edge(id1, id2, relationship="SIMILAR", weight=round(sim, 4))
            G.add_edge(id2, id1, relationship="SIMILAR", weight=round(sim, 4))

print(f"Grafo listo: {G.number_of_nodes()} nodos, {G.number_of_edges()} aristas")

# ========================
# 2. FUNCIÓN: BUSCAR CAMINANDO POR EL GRAFO
# ========================
def busca_en_grafo(consulta, max_hops=3, top_n=15, quiet=False):
    # Paso 1: Encontrar semillas (tablas más similares a la consulta)
    consulta_vec = vectorizer.transform([consulta])
    similitudes = cosine_similarity(consulta_vec, tfidf_matrix).flatten()
    
    semillas = []
    for idx, sim in enumerate(similitudes):
        if sim > 0.15:
            semillas.append((tabla_ids[idx], sim))
    
    if not semillas:
        print("No encontré nada similar")
        return []
    
    semillas = [s[0] for s in sorted(semillas, key=lambda x: x[1], reverse=True)[:3]]
    if not quiet:
        print(f"Semillas encontradas: {[G.nodes[s]['label'] for s in semillas]}")

    # Paso 2: Caminar por el grafo desde las semillas
    visitados = set()
    caminos = []
    
    for semilla in semillas:
        for vecino in nx.single_source_shortest_path_length(G, semilla, cutoff=max_hops):
            if vecino in visitados: continue
            if G.nodes[vecino]['type'] != 'Table': continue
            
            camino = nx.shortest_path(G, semilla, vecino)
            peso_camino = 0
            for i in range(len(camino)-1):
                edge = G[camino[i]][camino[i+1]]
                peso_camino += edge['weight'] if 'weight' in edge else 1.0
            
            # Bonificación: si el título del vecino también es similar
            idx_vecino = tabla_ids.index(vecino)
            sim_directa = similitudes[idx_vecino]
            
            score_final = (peso_camino * 0.7) + (sim_directa * 10)  # magia
            
            caminos.append({
                'score': score_final,
                'tabla': G.nodes[vecino]['label'],
                'url': G.nodes[vecino]['url'],
                'id': vecino,
                'camino': " → ".join([G.nodes[n]['label'][:30] for n in camino])
            })
            visitados.add(vecino)
    
    # Ordenar y devolver
    caminos.sort(key=lambda x: x['score'], reverse=True)

    if not quiet:
        print(f"\nBUSCANDO EN EL GRAFO: '{consulta.upper()}'\n")
        print("="*120)
        for i, r in enumerate(caminos[:top_n], 1):
            print(f"{i:2}. [SCORE {r['score']:.2f}] {r['tabla']}")
            print(f"    → {r['url']}")
            print(f"    Camino: {r['camino']}\n")
    
    return caminos[:top_n]

def dibujar_grafo(centro="table_1.2", radio=2):
    # Tomar solo nodos cercanos a una tabla central
    nodos_cercanos = nx.single_source_shortest_path_length(G, centro, cutoff=radio)
    subgrafo = G.subgraph(nodos_cercanos.keys())
    
    plt.figure(figsize=(14, 10))
    pos = nx.spring_layout(subgrafo, k=0.5, iterations=50)
    
    # Colores
    color_nodo = []
    for n in subgrafo.nodes():
        if G.nodes[n]['type'] == 'Section':
            color_nodo.append('lightblue')
        elif n == centro:
            color_nodo.append('red')
        else:
            color_nodo.append('lightgreen')
    
    # Dibujar
    nx.draw(subgrafo, pos, 
            node_color=color_nodo,
            node_size=800,
            with_labels=True,
            font_size=8,
            font_weight='bold',
            edge_color='gray',
            arrows=True)
    
    # Etiquetas de peso en aristas SIMILAR
    labels = {}
    for u, v, d in subgrafo.edges(data=True):
        if d['relationship'] == 'SIMILAR':
            labels[(u,v)] = f"{d['weight']:.2f}"
    
    nx.draw_networkx_edge_labels(subgrafo, pos, edge_labels=labels, font_size=7)
    
    plt.title(f"Grafo alrededor de: {G.nodes[centro]['label']}")
    plt.axis('off')
    plt.tight_layout()
    plt.savefig("grafo_wdi.png", dpi=300, bbox_inches='tight')
    plt.show()
    print("Imagen guardada: grafo_wdi.png")

def mostrar_grafo(G, max_nodes=150, seed=42):
    """
    Visualiza el grafo con estilos según el tipo de relación y nodo.
    - max_nodes: cantidad máxima de nodos a mostrar (por rendimiento)
    """
    # Si el grafo es muy grande, tomamos una muestra
    if G.number_of_nodes() > max_nodes:
        sub_nodes = list(G.nodes())[:max_nodes]
        G = G.subgraph(sub_nodes)
        print(f"Mostrando subgrafo de {len(sub_nodes)} nodos")

    plt.figure(figsize=(14, 10))
    pos = nx.spring_layout(G, seed=seed, k=0.5)

    # Colores según tipo de nodo
    color_map = []
    size_map = []
    for n, data in G.nodes(data=True):
        if data.get('type') == 'Table':
            color_map.append("#4C72B0")  # azul
            size_map.append(900)
        else:
            color_map.append("#C44E52")  # rojo
            size_map.append(400)

    # Separar las aristas por tipo de relación
    edges_contains = [(u, v) for u, v, d in G.edges(data=True) if d['relationship'] == 'CONTAINS']
    edges_similar = [(u, v) for u, v, d in G.edges(data=True) if d['relationship'] == 'SIMILAR']

    # Dibujar nodos
    nx.draw_networkx_nodes(G, pos, node_color=color_map, node_size=size_map, alpha=0.9, linewidths=1.2, edgecolors='white')

    # Dibujar etiquetas de los nodos
    labels = {n: data.get('label', '') for n, data in G.nodes(data=True)}
    nx.draw_networkx_labels(G, pos, labels, font_size=8, font_color='black')

    # Dibujar aristas según tipo
    nx.draw_networkx_edges(G, pos, edgelist=edges_contains, width=1.5, alpha=0.6, edge_color="#999999", arrows=True)
    nx.draw_networkx_edges(G, pos, edgelist=edges_similar, width=2, alpha=0.5, edge_color="#66CC66", style='dashed')

    # Leyenda personalizada
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', label='Tabla', markerfacecolor='#4C72B0', markersize=12),
        Line2D([0], [0], marker='o', color='w', label='Otro nodo', markerfacecolor='#C44E52', markersize=8),
        Line2D([0], [0], color='#999999', lw=2, label='CONTAINS'),
        Line2D([0], [0], color='#66CC66', lw=2, linestyle='--', label='SIMILAR'),
    ]
    plt.legend(handles=legend_elements, loc='upper left')

    plt.title("Relaciones entre tablas y nodos", fontsize=14, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()
    plt.show()

def guardar_links(palabras_clave, archivo_salida="links_wdi.json"):
    """
    Solo guarda: tema → url (el mejor)
    Súper simple, súper rápido.
    """
    print(f"Buscando {len(palabras_clave)} temas...")
    
    resultados = {}
    
    for tema in palabras_clave:

        # Usar el grafo para buscar
        caminos = busca_en_grafo(tema, max_hops=2, top_n=1,quiet=True)
        
        if caminos:
            mejor_url = caminos[0]['url']
            resultados[tema] = mejor_url
        else:
            resultados[tema] = None
            print(f"      → No encontrado")
    
    # Guardar JSON ultra simple
    with open(archivo_salida, 'w', encoding='utf-8') as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)
    
    print(f"\nLISTO! Guardado en: {archivo_salida}")


# ========================
# 3. PRUEBA REAL
# ========================
if __name__ == "__main__":
    print("GRAFO INTELIGENTE ACTIVADO\n")
    
    # Prueba estas joyas:
    busca_en_grafo("poverty rate", max_hops=3)
    busca_en_grafo("climate change agriculture emissions", max_hops=2)
    #busca_en_grafo("debt trade Latin America", max_hops=3)
    #busca_en_grafo("education girls employment", max_hops=4)

    #busca_en_grafo("Distribution of income", max_hops=3)
    #busca_en_grafo("Participation in education", max_hops=3)
    #busca_en_grafo("Mortality", max_hops=3)
    #busca_en_grafo("Urbanization", max_hops=4)
    
    # VER EL GRAFO DE POBREZA
    dibujar_grafo("table_2.15", radio=2) 
    mostrar_grafo(G)

    temas = [
        "Distribution of income",
        "Participation in education", 
        "Mortality",
        "Urbanization",
        "Climate change",
        "Women and Development"
    ]
    
    guardar_links(
            palabras_clave=temas,
            archivo_salida=r"C:\Users\luisd\OneDrive\Desktop\Explotacion Web\Trabajo-Integrador\data\wdi_links.json" 
        )