import csv
import json

class GraphExportPipeline:
    """
    Pipeline que separa items en dos archivos CSV:
    - nodes.csv: todos los nodos
    - edges.csv: todas las relaciones
    """
    
    def open_spider(self, spider):
        if spider.name != 'wdi_graph_spider':
            return
            
        # Abrir archivos CSV
        self.nodes_file = open('graph_nodes.csv', 'w', newline='', encoding='utf-8')
        self.edges_file = open('graph_edges.csv', 'w', newline='', encoding='utf-8')
        
        # Crear writers
        self.nodes_writer = csv.DictWriter(
            self.nodes_file,
            fieldnames=['node_id', 'node_type', 'label', 'properties'],
            extrasaction='ignore'
        )
        self.edges_writer = csv.DictWriter(
            self.edges_file,
            fieldnames=['edge_id', 'source_id', 'target_id', 'relationship_type', 'properties'],
            extrasaction='ignore'
        )
        
        # Escribir headers
        self.nodes_writer.writeheader()
        self.edges_writer.writeheader()
        
        # Sets para evitar duplicados
        self.seen_nodes = set()
        self.seen_edges = set()
    
    def close_spider(self, spider):
        if spider.name != 'wdi_graph_spider':
            return
            
        self.nodes_file.close()
        self.edges_file.close()
        
        spider.logger.info(f"Exported {len(self.seen_nodes)} unique nodes")
        spider.logger.info(f"Exported {len(self.seen_edges)} unique edges")
    
    def process_item(self, item, spider):
        if spider.name != 'wdi_graph_spider':
            return item
        
        item_type = item.get('_type')
        
        if item_type == 'node':
            node_id = item.get('node_id')
            
            if node_id not in self.seen_nodes:
                self.seen_nodes.add(node_id)
                self.nodes_writer.writerow({
                    'node_id': node_id,
                    'node_type': item.get('node_type'),
                    'label': item.get('label'),
                    'properties': item.get('properties', '{}')
                })
        
        elif item_type == 'edge':
            edge_id = item.get('edge_id')
            
            if edge_id not in self.seen_edges:
                self.seen_edges.add(edge_id)
                self.edges_writer.writerow({
                    'edge_id': edge_id,
                    'source_id': item.get('source_id'),
                    'target_id': item.get('target_id'),
                    'relationship_type': item.get('relationship_type'),
                    'properties': item.get('properties', '{}')
                })
        
        return item