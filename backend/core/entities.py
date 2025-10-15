#!/usr/bin/env python3
"""
Core entity definitions for Knowledge Graph
Defines nodes, edges, and graph structure
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set
from datetime import datetime
from enum import Enum
import json


class EntityType(str, Enum):
    """Types of entities in the knowledge graph"""
    REGULATION = "regulation"
    SECTION = "section"
    REQUIREMENT = "requirement"
    PRODUCT = "product"
    HAZARD = "hazard"
    STANDARD = "standard"
    CONCEPT = "concept"
    ORGANIZATION = "organization"


class RelationType(str, Enum):
    """Types of relationships between entities"""
    # Hierarchical
    CONTAINS = "contains"
    PART_OF = "part_of"
    BELONGS_TO = "belongs_to"

    # Semantic
    SIMILAR_TO = "similar_to"
    RELATED_TO = "related_to"
    REFERENCES = "references"

    # Compliance
    REQUIRES = "requires"
    PROHIBITS = "prohibits"
    REGULATES = "regulates"
    APPLIES_TO = "applies_to"

    # Temporal
    SUPERSEDES = "supersedes"
    AMENDS = "amends"

    # Causal
    CAUSES = "causes"
    MITIGATES = "mitigates"


@dataclass
class Entity:
    """Base entity in the knowledge graph"""

    id: str
    name: str
    entity_type: EntityType
    description: str = ""
    properties: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "entity_type": self.entity_type.value,
            "description": self.description,
            "properties": self.properties,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "has_embedding": self.embedding is not None
        }

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        return isinstance(other, Entity) and self.id == other.id


@dataclass
class Relationship:
    """Relationship between two entities"""

    id: str
    source_id: str
    target_id: str
    relation_type: RelationType
    weight: float = 1.0
    confidence: float = 1.0
    properties: Dict[str, Any] = field(default_factory=dict)
    context: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert relationship to dictionary"""
        return {
            "id": self.id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "relation_type": self.relation_type.value,
            "weight": self.weight,
            "confidence": self.confidence,
            "properties": self.properties,
            "context": self.context,
            "created_at": self.created_at.isoformat()
        }

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        return isinstance(other, Relationship) and self.id == other.id


@dataclass
class GraphNode:
    """Node in the graph with connections"""

    entity: Entity
    neighbors: Set[str] = field(default_factory=set)
    incoming_edges: Set[str] = field(default_factory=set)
    outgoing_edges: Set[str] = field(default_factory=set)

    @property
    def degree(self) -> int:
        """Total degree (in + out)"""
        return len(self.neighbors)

    @property
    def in_degree(self) -> int:
        """Incoming degree"""
        return len(self.incoming_edges)

    @property
    def out_degree(self) -> int:
        """Outgoing degree"""
        return len(self.outgoing_edges)

    def add_neighbor(self, neighbor_id: str, edge_id: str, is_outgoing: bool = True):
        """Add a neighbor connection"""
        self.neighbors.add(neighbor_id)
        if is_outgoing:
            self.outgoing_edges.add(edge_id)
        else:
            self.incoming_edges.add(edge_id)


class KnowledgeGraph:
    """Main knowledge graph structure"""

    def __init__(self, name: str = "CPSC Knowledge Graph"):
        self.name = name
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: Dict[str, Relationship] = {}
        self.entity_index: Dict[EntityType, Set[str]] = {
            entity_type: set() for entity_type in EntityType
        }
        self.created_at = datetime.now()
        self.metadata: Dict[str, Any] = {}

    def add_entity(self, entity: Entity) -> bool:
        """Add an entity to the graph"""
        if entity.id in self.nodes:
            return False

        node = GraphNode(entity=entity)
        self.nodes[entity.id] = node
        self.entity_index[entity.entity_type].add(entity.id)
        return True

    def add_relationship(self, relationship: Relationship) -> bool:
        """Add a relationship to the graph"""
        if relationship.id in self.edges:
            return False

        # Check if source and target exist
        if relationship.source_id not in self.nodes or relationship.target_id not in self.nodes:
            return False

        self.edges[relationship.id] = relationship

        # Update node connections
        source_node = self.nodes[relationship.source_id]
        target_node = self.nodes[relationship.target_id]

        source_node.add_neighbor(relationship.target_id, relationship.id, is_outgoing=True)
        target_node.add_neighbor(relationship.source_id, relationship.id, is_outgoing=False)

        return True

    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """Get an entity by ID"""
        node = self.nodes.get(entity_id)
        return node.entity if node else None

    def get_relationship(self, relationship_id: str) -> Optional[Relationship]:
        """Get a relationship by ID"""
        return self.edges.get(relationship_id)

    def get_neighbors(self, entity_id: str) -> List[Entity]:
        """Get all neighboring entities"""
        node = self.nodes.get(entity_id)
        if not node:
            return []

        neighbors = []
        for neighbor_id in node.neighbors:
            neighbor_node = self.nodes.get(neighbor_id)
            if neighbor_node:
                neighbors.append(neighbor_node.entity)

        return neighbors

    def get_relationships_for_entity(self, entity_id: str) -> List[Relationship]:
        """Get all relationships for an entity"""
        node = self.nodes.get(entity_id)
        if not node:
            return []

        relationships = []
        for edge_id in node.outgoing_edges | node.incoming_edges:
            rel = self.edges.get(edge_id)
            if rel:
                relationships.append(rel)

        return relationships

    def get_entities_by_type(self, entity_type: EntityType) -> List[Entity]:
        """Get all entities of a specific type"""
        entity_ids = self.entity_index.get(entity_type, set())
        entities = []
        for entity_id in entity_ids:
            entity = self.get_entity(entity_id)
            if entity:
                entities.append(entity)
        return entities

    def search_entities(self, query: str, entity_type: Optional[EntityType] = None) -> List[Entity]:
        """Simple text search for entities"""
        query_lower = query.lower()
        results = []

        nodes_to_search = self.nodes.values()
        if entity_type:
            entity_ids = self.entity_index.get(entity_type, set())
            nodes_to_search = [self.nodes[eid] for eid in entity_ids if eid in self.nodes]

        for node in nodes_to_search:
            entity = node.entity
            if (query_lower in entity.name.lower() or
                query_lower in entity.description.lower()):
                results.append(entity)

        return results

    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        stats = {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "nodes_by_type": {},
            "avg_degree": 0,
            "max_degree": 0,
            "density": 0
        }

        # Count by type
        for entity_type, entity_ids in self.entity_index.items():
            stats["nodes_by_type"][entity_type.value] = len(entity_ids)

        # Calculate degree statistics
        if self.nodes:
            degrees = [node.degree for node in self.nodes.values()]
            stats["avg_degree"] = sum(degrees) / len(degrees)
            stats["max_degree"] = max(degrees)

        # Calculate density
        n = len(self.nodes)
        if n > 1:
            max_edges = n * (n - 1)
            stats["density"] = len(self.edges) / max_edges if max_edges > 0 else 0

        return stats

    def to_dict(self) -> Dict[str, Any]:
        """Export graph to dictionary"""
        return {
            "name": self.name,
            "created_at": self.created_at.isoformat(),
            "metadata": self.metadata,
            "statistics": self.get_statistics(),
            "nodes": [node.entity.to_dict() for node in self.nodes.values()],
            "edges": [edge.to_dict() for edge in self.edges.values()]
        }

    def to_json(self, indent: int = 2) -> str:
        """Export graph to JSON"""
        return json.dumps(self.to_dict(), indent=indent)

    def export_for_visualization(self, max_nodes: int = 500) -> Dict[str, Any]:
        """Export graph in format suitable for D3.js visualization"""
        nodes_list = list(self.nodes.values())[:max_nodes]

        # Create node index for edges
        node_ids = {node.entity.id for node in nodes_list}

        # Filter edges that connect included nodes
        edges_list = []
        for edge in self.edges.values():
            if edge.source_id in node_ids and edge.target_id in node_ids:
                edges_list.append(edge)

        return {
            "nodes": [
                {
                    "id": node.entity.id,
                    "name": node.entity.name,
                    "type": node.entity.entity_type.value,
                    "degree": node.degree,
                    "properties": node.entity.properties
                }
                for node in nodes_list
            ],
            "links": [
                {
                    "source": edge.source_id,
                    "target": edge.target_id,
                    "type": edge.relation_type.value,
                    "weight": edge.weight,
                    "confidence": edge.confidence
                }
                for edge in edges_list
            ]
        }


if __name__ == "__main__":
    # Test the knowledge graph
    kg = KnowledgeGraph()

    # Create test entities
    entity1 = Entity(
        id="reg_1",
        name="Regulation 1",
        entity_type=EntityType.REGULATION,
        description="Test regulation"
    )

    entity2 = Entity(
        id="sec_1",
        name="Section 1",
        entity_type=EntityType.SECTION,
        description="Test section"
    )

    # Add entities
    kg.add_entity(entity1)
    kg.add_entity(entity2)

    # Create relationship
    rel = Relationship(
        id="rel_1",
        source_id="reg_1",
        target_id="sec_1",
        relation_type=RelationType.CONTAINS
    )

    kg.add_relationship(rel)

    print("✅ Knowledge Graph Test")
    print(f"   Nodes: {len(kg.nodes)}")
    print(f"   Edges: {len(kg.edges)}")
    print(f"   Statistics: {kg.get_statistics()}")
