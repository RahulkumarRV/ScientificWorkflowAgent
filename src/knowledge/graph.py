"""
Knowledge graph for scientific tool discovery and workflow planning.

This module implements a knowledge graph that captures relationships between
tools, data types, scientific domains, and use cases for intelligent
tool selection and workflow construction.
"""

import networkx as nx
from typing import Dict, List, Any, Set, Tuple, Optional
import json
import numpy as np
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class GraphNode:
    """A node in the knowledge graph."""
    id: str
    type: str  # tool, domain, data_type, use_case, algorithm
    properties: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "properties": self.properties
        }


@dataclass
class GraphEdge:
    """An edge in the knowledge graph."""
    source: str
    target: str
    relation: str  # processes, produces, belongs_to, similar_to, used_in
    weight: float = 1.0
    properties: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "relation": self.relation,
            "weight": self.weight,
            "properties": self.properties or {}
        }


class KnowledgeGraph:
    """
    Knowledge graph for scientific tool discovery and workflow planning.
    
    The graph captures relationships between:
    - Tools and their capabilities
    - Scientific domains and subdisciplines
    - Data types and formats
    - Use cases and applications
    - Algorithms and methods
    """
    
    def __init__(self, graph_file: Optional[str] = None):
        """Initialize the knowledge graph."""
        self.graph = nx.DiGraph()
        self.graph_file = graph_file or "data/knowledge_graph.json"
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        
        # Cache for similarity computations
        self._similarity_cache: Dict[str, np.ndarray] = {}
        self._text_vectors: Optional[np.ndarray] = None
        self._node_texts: List[str] = []
        
        self._initialize_graph()
        self._load_graph()
    
    def _initialize_graph(self):
        """Initialize the graph with core scientific domains and concepts."""
        # Scientific domains
        domains = [
            ("environmental_science", {"description": "Study of the environment and environmental problems"}),
            ("hydrology", {"description": "Study of water movement, distribution, and quality"}),
            ("agriculture", {"description": "Science of farming and agricultural practices"}),
            ("ecology", {"description": "Study of organisms and their environment"}),
            ("geospatial", {"description": "Analysis of geographic and spatial data"}),
            ("climate", {"description": "Study of weather patterns and climate change"}),
            ("remote_sensing", {"description": "Acquisition of information about objects from a distance"}),
            ("forestry", {"description": "Science and craft of creating and managing forests"}),
            ("conservation", {"description": "Protection and preservation of natural resources"}),
        ]
        
        for domain_id, properties in domains:
            self.add_node(GraphNode(domain_id, "domain", properties))
        
        # Data types
        data_types = [
            ("raster", {"description": "Grid-based spatial data"}),
            ("vector", {"description": "Point, line, and polygon spatial data"}),
            ("tabular", {"description": "Structured data in rows and columns"}),
            ("time_series", {"description": "Sequential data points over time"}),
            ("satellite_imagery", {"description": "Images captured by satellites"}),
            ("weather_data", {"description": "Meteorological observations and forecasts"}),
            ("species_data", {"description": "Information about plant and animal species"}),
            ("soil_data", {"description": "Information about soil properties"}),
        ]
        
        for data_type_id, properties in data_types:
            self.add_node(GraphNode(data_type_id, "data_type", properties))
        
        # Common use cases
        use_cases = [
            ("watershed_analysis", {"description": "Analysis of watershed characteristics and processes"}),
            ("land_use_change", {"description": "Detection and analysis of land use changes"}),
            ("species_distribution", {"description": "Modeling species habitat and distribution"}),
            ("accessibility_analysis", {"description": "Analysis of spatial accessibility to services"}),
            ("environmental_monitoring", {"description": "Tracking environmental conditions over time"}),
            ("risk_assessment", {"description": "Evaluation of environmental and agricultural risks"}),
            ("restoration_planning", {"description": "Planning for ecosystem restoration"}),
        ]
        
        for use_case_id, properties in use_cases:
            self.add_node(GraphNode(use_case_id, "use_case", properties))
        
        # Add relationships between domains and use cases
        domain_use_case_relations = [
            ("hydrology", "watershed_analysis", "includes"),
            ("agriculture", "accessibility_analysis", "uses"),
            ("ecology", "species_distribution", "includes"),
            ("environmental_science", "environmental_monitoring", "includes"),
            ("forestry", "restoration_planning", "includes"),
            ("geospatial", "land_use_change", "enables"),
            ("conservation", "restoration_planning", "includes"),
        ]
        
        for domain, use_case, relation in domain_use_case_relations:
            self.add_edge(GraphEdge(domain, use_case, relation, weight=0.8))
        
        # Add relationships between data types and use cases
        data_use_case_relations = [
            ("raster", "land_use_change", "enables"),
            ("vector", "watershed_analysis", "enables"),
            ("satellite_imagery", "environmental_monitoring", "enables"),
            ("species_data", "species_distribution", "required_for"),
            ("weather_data", "risk_assessment", "enables"),
            ("tabular", "accessibility_analysis", "enables"),
        ]
        
        for data_type, use_case, relation in data_use_case_relations:
            self.add_edge(GraphEdge(data_type, use_case, relation, weight=0.7))
    
    def add_node(self, node: GraphNode):
        """Add a node to the knowledge graph."""
        self.graph.add_node(node.id, **node.properties, node_type=node.type)
        self._invalidate_cache()
    
    def add_edge(self, edge: GraphEdge):
        """Add an edge to the knowledge graph."""
        self.graph.add_edge(
            edge.source, 
            edge.target, 
            relation=edge.relation,
            weight=edge.weight,
            **edge.properties or {}
        )
    
    def _invalidate_cache(self):
        """Invalidate similarity caches when graph changes."""
        self._similarity_cache.clear()
        self._text_vectors = None
        self._node_texts = []
    
    def _build_text_vectors(self):
        """Build text vectors for similarity computation."""
        if self._text_vectors is not None:
            return
        
        self._node_texts = []
        for node_id in self.graph.nodes():
            node_data = self.graph.nodes[node_id]
            text_parts = [
                node_id,
                node_data.get('description', ''),
                node_data.get('node_type', ''),
                ' '.join(node_data.get('capabilities', [])),
                ' '.join(node_data.get('domains', []))
            ]
            self._node_texts.append(' '.join(text_parts))
        
        if self._node_texts:
            self._text_vectors = self.vectorizer.fit_transform(self._node_texts)
    
    def find_tools(self, 
                   domains: List[str] = None,
                   data_types: List[str] = None,
                   capabilities: List[str] = None,
                   use_case: str = None) -> List[Dict[str, Any]]:
        """
        Find tools based on domains, data types, capabilities, or use cases.
        
        Args:
            domains: List of scientific domains
            data_types: List of data types the tool should handle
            capabilities: List of required capabilities
            use_case: Specific use case
            
        Returns:
            List of matching tools with relevance scores
        """
        candidate_tools = []
        
        # Get all tool nodes
        tool_nodes = [n for n in self.graph.nodes() if self.graph.nodes[n].get('node_type') == 'tool']
        
        for tool_id in tool_nodes:
            tool_data = self.graph.nodes[tool_id]
            score = 0.0
            
            # Score based on domain match
            if domains:
                tool_domains = tool_data.get('domains', [])
                domain_matches = len(set(domains) & set(tool_domains))
                if domain_matches > 0:
                    score += domain_matches / len(domains) * 0.4
            
            # Score based on data type compatibility
            if data_types:
                tool_input_types = tool_data.get('input_types', [])
                tool_output_types = tool_data.get('output_types', [])
                data_type_matches = len(set(data_types) & (set(tool_input_types) | set(tool_output_types)))
                if data_type_matches > 0:
                    score += data_type_matches / len(data_types) * 0.3
            
            # Score based on capabilities
            if capabilities:
                tool_capabilities = tool_data.get('capabilities', [])
                capability_matches = len(set(capabilities) & set(tool_capabilities))
                if capability_matches > 0:
                    score += capability_matches / len(capabilities) * 0.3
            
            # Bonus for direct use case connection
            if use_case and self.graph.has_edge(tool_id, use_case):
                score += 0.2
            
            if score > 0:
                candidate_tools.append({
                    'tool_id': tool_id,
                    'score': score,
                    'metadata': tool_data
                })
        
        # Sort by score descending
        candidate_tools.sort(key=lambda x: x['score'], reverse=True)
        
        return candidate_tools
    
    def rank_tools(self, tools: List[Dict[str, Any]], query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Rank tools based on relevance to the query using graph-based scoring.
        
        Args:
            tools: List of candidate tools
            query: Parsed query with intent and requirements
            
        Returns:
            Ranked list of tools
        """
        if not tools:
            return []
        
        # Build text vectors if needed
        self._build_text_vectors()
        
        # Create query text
        query_text = ' '.join([
            query.get('intent', ''),
            ' '.join(query.get('domains', [])),
            ' '.join(query.get('data_sources', [])),
            ' '.join(query.get('output_types', []))
        ])
        
        if not query_text.strip():
            return tools
        
        # Vectorize query
        query_vector = self.vectorizer.transform([query_text])
        
        # Calculate similarities and re-rank
        for tool in tools:
            tool_id = tool.get('tool_id', tool.get('name'))
            if tool_id in [n for n in self.graph.nodes()]:
                # Find tool in text vectors
                try:
                    node_idx = list(self.graph.nodes()).index(tool_id)
                    tool_vector = self._text_vectors[node_idx:node_idx+1]
                    similarity = cosine_similarity(query_vector, tool_vector)[0][0]
                    
                    # Combine original score with similarity
                    original_score = tool.get('score', 0.0)
                    tool['score'] = 0.6 * original_score + 0.4 * similarity
                except (ValueError, IndexError):
                    pass
        
        # Re-sort by updated scores
        tools.sort(key=lambda x: x.get('score', 0.0), reverse=True)
        
        return tools
    
    def suggest_workflow_improvements(self, workflow: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Suggest improvements to an existing workflow based on graph analysis.
        
        Args:
            workflow: Current workflow specification
            
        Returns:
            List of suggested improvements
        """
        suggestions = []
        
        workflow_tools = workflow.get('tools', [])
        if not workflow_tools:
            return suggestions
        
        # Analyze tool sequence for potential improvements
        for i, tool_name in enumerate(workflow_tools):
            if tool_name not in self.graph.nodes():
                continue
            
            # Find alternative tools
            tool_data = self.graph.nodes[tool_name]
            tool_domains = tool_data.get('domains', [])
            tool_capabilities = tool_data.get('capabilities', [])
            
            alternatives = self.find_tools(
                domains=tool_domains,
                capabilities=tool_capabilities
            )
            
            # Filter out current tool and suggest top alternatives
            alternatives = [alt for alt in alternatives if alt['tool_id'] != tool_name]
            if alternatives:
                suggestions.append({
                    'type': 'tool_substitution',
                    'position': i,
                    'current_tool': tool_name,
                    'alternatives': alternatives[:3],
                    'reason': 'Higher scoring alternatives available'
                })
        
        # Look for missing tools that could enhance the workflow
        workflow_domains = set()
        for tool_name in workflow_tools:
            if tool_name in self.graph.nodes():
                tool_domains = self.graph.nodes[tool_name].get('domains', [])
                workflow_domains.update(tool_domains)
        
        # Find complementary tools
        for domain in workflow_domains:
            domain_tools = self.find_tools(domains=[domain])
            missing_tools = [
                tool for tool in domain_tools 
                if tool['tool_id'] not in workflow_tools
            ]
            
            if missing_tools:
                suggestions.append({
                    'type': 'tool_addition',
                    'domain': domain,
                    'suggested_tools': missing_tools[:2],
                    'reason': f'Additional {domain} tools could enhance analysis'
                })
        
        return suggestions
    
    def get_tool_relationships(self, tool_id: str) -> Dict[str, List[str]]:
        """Get relationships for a specific tool."""
        if tool_id not in self.graph.nodes():
            return {}
        
        relationships = {
            'processes': [],  # Data types this tool processes
            'produces': [],   # Data types this tool produces
            'belongs_to': [], # Domains this tool belongs to
            'used_in': [],    # Use cases this tool is used in
            'similar_to': []  # Similar tools
        }
        
        # Outgoing edges
        for target in self.graph.successors(tool_id):
            edge_data = self.graph.edges[tool_id, target]
            relation = edge_data.get('relation', 'related_to')
            relationships.setdefault(relation, []).append(target)
        
        # Incoming edges
        for source in self.graph.predecessors(tool_id):
            edge_data = self.graph.edges[source, tool_id]
            relation = edge_data.get('relation', 'related_to')
            # Reverse the relationship for incoming edges
            if relation == 'processes':
                relationships['processed_by'].append(source)
            elif relation == 'produces':
                relationships['produced_by'].append(source)
        
        return relationships
    
    def add_tool_to_graph(self, tool_metadata: Dict[str, Any]):
        """Add a tool and its relationships to the knowledge graph."""
        tool_id = tool_metadata['name']
        
        # Add tool node
        self.add_node(GraphNode(
            id=tool_id,
            type="tool",
            properties=tool_metadata
        ))
        
        # Add relationships to domains
        for domain in tool_metadata.get('domains', []):
            if domain in self.graph.nodes():
                self.add_edge(GraphEdge(tool_id, domain, "belongs_to", weight=0.8))
        
        # Add relationships to data types
        for input_type in tool_metadata.get('input_types', []):
            if input_type in self.graph.nodes():
                self.add_edge(GraphEdge(tool_id, input_type, "processes", weight=0.7))
        
        for output_type in tool_metadata.get('output_types', []):
            if output_type in self.graph.nodes():
                self.add_edge(GraphEdge(output_type, tool_id, "produces", weight=0.7))
        
        # Add relationships to use cases based on capabilities
        for capability in tool_metadata.get('capabilities', []):
            # Find use cases that match this capability
            for use_case_id in self.graph.nodes():
                if self.graph.nodes[use_case_id].get('node_type') == 'use_case':
                    use_case_desc = self.graph.nodes[use_case_id].get('description', '')
                    if capability.lower() in use_case_desc.lower():
                        self.add_edge(GraphEdge(tool_id, use_case_id, "used_in", weight=0.6))
        
        self._save_graph()
    
    def _save_graph(self):
        """Save the knowledge graph to file."""
        import os
        graph_data = {
            'nodes': [
                {
                    'id': node_id,
                    'type': data.get('node_type', 'unknown'),
                    'properties': {k: v for k, v in data.items() if k != 'node_type'}
                }
                for node_id, data in self.graph.nodes(data=True)
            ],
            'edges': [
                {
                    'source': source,
                    'target': target,
                    'relation': data.get('relation', 'related_to'),
                    'weight': data.get('weight', 1.0),
                    'properties': {k: v for k, v in data.items() if k not in ['relation', 'weight']}
                }
                for source, target, data in self.graph.edges(data=True)
            ]
        }
        
        import os
        os.makedirs(os.path.dirname(self.graph_file), exist_ok=True)
        with open(self.graph_file, 'w') as f:
            json.dump(graph_data, f, indent=2)
    
    def _load_graph(self):
        """Load the knowledge graph from file."""
        import os
        if not os.path.exists(self.graph_file):
            return
        
        try:
            with open(self.graph_file, 'r') as f:
                graph_data = json.load(f)
            
            # Load nodes
            for node_data in graph_data.get('nodes', []):
                self.add_node(GraphNode(
                    id=node_data['id'],
                    type=node_data['type'],
                    properties=node_data['properties']
                ))
            
            # Load edges
            for edge_data in graph_data.get('edges', []):
                self.add_edge(GraphEdge(
                    source=edge_data['source'],
                    target=edge_data['target'],
                    relation=edge_data['relation'],
                    weight=edge_data['weight'],
                    properties=edge_data['properties']
                ))
                
        except Exception as e:
            print(f"Warning: Could not load knowledge graph: {e}")
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """Get statistics about the knowledge graph."""
        return {
            'total_nodes': self.graph.number_of_nodes(),
            'total_edges': self.graph.number_of_edges(),
            'node_types': {
                node_type: len([n for n in self.graph.nodes() 
                              if self.graph.nodes[n].get('node_type') == node_type])
                for node_type in set(self.graph.nodes[n].get('node_type', 'unknown') 
                                   for n in self.graph.nodes())
            },
            'edge_relations': {
                relation: len([e for e in self.graph.edges(data=True) 
                             if e[2].get('relation') == relation])
                for relation in set(e[2].get('relation', 'unknown') 
                                  for e in self.graph.edges(data=True))
            }
        }