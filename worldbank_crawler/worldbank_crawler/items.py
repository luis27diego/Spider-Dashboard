#ITEMS.PY
import scrapy

class GraphNode(scrapy.Item):
    """
    Representa un nodo en el grafo
    """
    _type = scrapy.Field()  # Siempre 'node'
    node_id = scrapy.Field()  # ID único del nodo
    node_type = scrapy.Field()  # Tipo: Section, Table, Indicator
    label = scrapy.Field()  # Nombre visible del nodo
    section_id = scrapy.Field()  # Si es Section
    table_id = scrapy.Field()  # Si es Table
    indicator_id = scrapy.Field()  # Si es Indicator
    properties = scrapy.Field()  # JSON con propiedades adicionales

class GraphEdge(scrapy.Item):
    """
    Representa una relación (edge) en el grafo
    """
    _type = scrapy.Field()  # Siempre 'edge'
    edge_id = scrapy.Field()  # ID único de la relación
    source_id = scrapy.Field()  # ID del nodo origen
    target_id = scrapy.Field()  # ID del nodo destino
    relationship_type = scrapy.Field()  # Tipo: CONTAINS, HAS_INDICATOR, etc.
    properties = scrapy.Field()  # JSON con propiedades adicionales