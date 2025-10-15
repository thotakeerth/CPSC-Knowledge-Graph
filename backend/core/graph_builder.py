#!/usr/bin/env python3
"""
Knowledge Graph Builder
Builds knowledge graph from CPSC regulation data using LLM extraction
"""

import logging
import sqlite3
from typing import List, Dict, Any, Optional
from pathlib import Path
import json

from entities import (
    Entity, Relationship, KnowledgeGraph,
    EntityType, RelationType
)

import sys
sys.path.append(str(Path(__file__).parent.parent / "llm"))
from llm_client import LLMClient, EntityExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Load data from SQLite database"""

    def __init__(self, db_path: str):
        self.db_path = db_path

    def load_regulations(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Load regulations from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            query = """
            SELECT * FROM regulations
            ORDER BY section_number
            """
            if limit:
                query += f" LIMIT {limit}"

            cursor.execute(query)
            rows = cursor.fetchall()

            regulations = [dict(row) for row in rows]
            conn.close()

            logger.info(f"✅ Loaded {len(regulations)} regulations from database")
            return regulations

        except Exception as e:
            logger.error(f"❌ Failed to load regulations: {e}")
            return []


class GraphBuilder:
    """Build knowledge graph from regulation data"""

    def __init__(self, llm_client: Optional[LLMClient] = None, use_llm: bool = True):
        """
        Initialize graph builder

        Args:
            llm_client: LLM client for entity extraction
            use_llm: Whether to use LLM for extraction (False = rule-based only)
        """
        self.use_llm = use_llm
        self.llm_client = llm_client
        self.entity_extractor = EntityExtractor(llm_client) if llm_client and use_llm else None
        self.graph = KnowledgeGraph()

    def build_from_database(self, db_path: str, limit: Optional[int] = None) -> KnowledgeGraph:
        """
        Build knowledge graph from SQLite database

        Args:
            db_path: Path to SQLite database
            limit: Maximum number of regulations to process

        Returns:
            KnowledgeGraph
        """
        logger.info("🚀 Starting knowledge graph construction...")

        # Load data
        loader = DataLoader(db_path)
        regulations = loader.load_regulations(limit)

        if not regulations:
            logger.error("❌ No regulations found in database")
            return self.graph

        # Build graph
        logger.info(f"📊 Processing {len(regulations)} regulations...")

        for idx, reg in enumerate(regulations):
            if idx % 10 == 0:
                logger.info(f"   Progress: {idx}/{len(regulations)}")

            self._process_regulation(reg)

        # Build relationships
        self._build_semantic_relationships()
        self._build_hierarchical_relationships()

        stats = self.graph.get_statistics()
        logger.info(f"✅ Knowledge graph built successfully!")
        logger.info(f"   Nodes: {stats['total_nodes']}")
        logger.info(f"   Edges: {stats['total_edges']}")
        logger.info(f"   Avg Degree: {stats['avg_degree']:.2f}")

        return self.graph

    def _process_regulation(self, reg: Dict[str, Any]):
        """Process a single regulation and extract entities"""

        # Create regulation entity
        reg_id = f"reg_{reg.get('id', reg.get('section_number', 'unknown'))}"
        regulation_entity = Entity(
            id=reg_id,
            name=reg.get("section_number", "Unknown"),
            entity_type=EntityType.REGULATION,
            description=reg.get("subject", ""),
            properties={
                "text": reg.get("text", ""),
                "citation": reg.get("citation", ""),
                "chapter": reg.get("chapter", ""),
                "part": reg.get("part", ""),
                "subchapter": reg.get("subchapter", ""),
            }
        )

        self.graph.add_entity(regulation_entity)

        # Extract entities using LLM if available
        if self.entity_extractor and self.use_llm:
            try:
                text = reg.get("text", "")
                if len(text) > 100:  # Only process substantial text
                    context = {
                        "section": reg.get("section_number"),
                        "subject": reg.get("subject")
                    }
                    extracted_entities = self.entity_extractor.extract_entities(text, context)

                    for ent_data in extracted_entities:
                        self._add_extracted_entity(ent_data, reg_id)

            except Exception as e:
                logger.error(f"❌ LLM extraction failed for {reg_id}: {e}")

        # Rule-based extraction (always runs)
        self._extract_entities_rule_based(reg, reg_id)

    def _add_extracted_entity(self, ent_data: Dict[str, Any], parent_reg_id: str):
        """Add an entity extracted by LLM"""

        # Map LLM entity type to our EntityType
        type_mapping = {
            "regulation": EntityType.REGULATION,
            "section": EntityType.SECTION,
            "requirement": EntityType.REQUIREMENT,
            "product": EntityType.PRODUCT,
            "hazard": EntityType.HAZARD,
            "standard": EntityType.STANDARD,
            "organization": EntityType.ORGANIZATION,
            "concept": EntityType.CONCEPT
        }

        entity_type_str = ent_data.get("type", "concept").lower()
        entity_type = type_mapping.get(entity_type_str, EntityType.CONCEPT)

        entity_id = f"{entity_type.value}_{self._sanitize_id(ent_data['name'])}"

        # Check if entity already exists
        if self.graph.get_entity(entity_id):
            # Just add relationship to parent
            self._add_relationship(
                parent_reg_id,
                entity_id,
                RelationType.REFERENCES,
                confidence=0.8
            )
            return

        entity = Entity(
            id=entity_id,
            name=ent_data.get("name", "Unknown"),
            entity_type=entity_type,
            description=ent_data.get("description", ""),
            properties=ent_data.get("properties", {})
        )

        self.graph.add_entity(entity)

        # Add relationship to parent regulation
        self._add_relationship(
            parent_reg_id,
            entity_id,
            RelationType.CONTAINS,
            confidence=ent_data.get("confidence", 0.9)
        )

    def _extract_entities_rule_based(self, reg: Dict[str, Any], reg_id: str):
        """Extract entities using rule-based methods"""

        text = reg.get("text", "").lower()
        subject = reg.get("subject", "").lower()

        # Extract requirements (keywords: shall, must, required, etc.)
        requirement_keywords = ["shall", "must", "required", "mandatory"]
        for keyword in requirement_keywords:
            if keyword in text:
                req_id = f"req_{reg_id}_{keyword}"
                if not self.graph.get_entity(req_id):
                    req_entity = Entity(
                        id=req_id,
                        name=f"Requirement: {keyword}",
                        entity_type=EntityType.REQUIREMENT,
                        description=f"Requirement identified by keyword '{keyword}'",
                        properties={"keyword": keyword, "source_reg": reg_id}
                    )
                    self.graph.add_entity(req_entity)
                    self._add_relationship(reg_id, req_id, RelationType.CONTAINS)

        # Extract products (common product categories)
        product_keywords = [
            "toy", "furniture", "clothing", "mattress", "lighter",
            "fabric", "carpet", "upholstery", "appliance", "device"
        ]
        for product in product_keywords:
            if product in text or product in subject:
                prod_id = f"product_{product}"
                if not self.graph.get_entity(prod_id):
                    prod_entity = Entity(
                        id=prod_id,
                        name=product.capitalize(),
                        entity_type=EntityType.PRODUCT,
                        description=f"Product category: {product}",
                        properties={"category": product}
                    )
                    self.graph.add_entity(prod_entity)

                self._add_relationship(reg_id, prod_id, RelationType.APPLIES_TO)

        # Extract hazards
        hazard_keywords = [
            "fire", "flame", "burn", "toxic", "poison", "chok", "strangle",
            "electric", "shock", "injury", "hazard", "danger"
        ]
        for hazard in hazard_keywords:
            if hazard in text or hazard in subject:
                hazard_id = f"hazard_{hazard}"
                if not self.graph.get_entity(hazard_id):
                    hazard_entity = Entity(
                        id=hazard_id,
                        name=f"{hazard.capitalize()} Hazard",
                        entity_type=EntityType.HAZARD,
                        description=f"Safety hazard: {hazard}",
                        properties={"hazard_type": hazard}
                    )
                    self.graph.add_entity(hazard_entity)

                self._add_relationship(reg_id, hazard_id, RelationType.REGULATES)

    def _build_semantic_relationships(self):
        """Build semantic relationships between entities"""
        logger.info("🧠 Building semantic relationships...")

        # Get all regulations
        regulations = self.graph.get_entities_by_type(EntityType.REGULATION)

        # Simple keyword-based similarity
        for i, reg1 in enumerate(regulations):
            for reg2 in regulations[i+1:]:
                similarity = self._calculate_similarity(reg1, reg2)

                if similarity > 0.6:
                    rel_type = RelationType.SIMILAR_TO if similarity > 0.8 else RelationType.RELATED_TO
                    self._add_relationship(
                        reg1.id,
                        reg2.id,
                        rel_type,
                        weight=similarity,
                        confidence=similarity
                    )

    def _build_hierarchical_relationships(self):
        """Build hierarchical relationships based on CFR structure"""
        logger.info("📊 Building hierarchical relationships...")

        regulations = self.graph.get_entities_by_type(EntityType.REGULATION)

        # Group by chapter and part
        chapters = {}
        parts = {}

        for reg in regulations:
            chapter = reg.properties.get("chapter", "")
            part = reg.properties.get("part", "")

            if chapter:
                if chapter not in chapters:
                    chapters[chapter] = []
                chapters[chapter].append(reg.id)

            if part:
                if part not in parts:
                    parts[part] = []
                parts[part].append(reg.id)

        # Create relationships within same chapter/part
        for regs in chapters.values():
            if len(regs) > 1:
                for i in range(len(regs) - 1):
                    self._add_relationship(
                        regs[i],
                        regs[i+1],
                        RelationType.RELATED_TO,
                        weight=0.7,
                        confidence=0.9,
                        context="Same chapter"
                    )

    def _calculate_similarity(self, entity1: Entity, entity2: Entity) -> float:
        """Calculate simple keyword-based similarity between entities"""

        text1 = f"{entity1.name} {entity1.description}".lower()
        text2 = f"{entity2.name} {entity2.description}".lower()

        # Simple word overlap
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union) if union else 0.0

    def _add_relationship(
        self,
        source_id: str,
        target_id: str,
        relation_type: RelationType,
        weight: float = 1.0,
        confidence: float = 1.0,
        context: str = ""
    ):
        """Add a relationship to the graph"""

        rel_id = f"{source_id}_{relation_type.value}_{target_id}"

        # Check if relationship already exists
        if self.graph.get_relationship(rel_id):
            return

        relationship = Relationship(
            id=rel_id,
            source_id=source_id,
            target_id=target_id,
            relation_type=relation_type,
            weight=weight,
            confidence=confidence,
            context=context
        )

        self.graph.add_relationship(relationship)

    @staticmethod
    def _sanitize_id(text: str) -> str:
        """Sanitize text to create valid ID"""
        return text.lower().replace(" ", "_").replace("-", "_")[:50]


if __name__ == "__main__":
    # Test graph builder
    print("🧪 Testing Graph Builder...")

    # Path to database
    db_path = Path(__file__).parent.parent.parent.parent / "regulations.db"

    if not db_path.exists():
        print(f"❌ Database not found at {db_path}")
    else:
        # Test without LLM first
        builder = GraphBuilder(use_llm=False)
        graph = builder.build_from_database(str(db_path), limit=20)

        print(f"\n✅ Graph Statistics:")
        stats = graph.get_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")

        # Export sample
        export_data = graph.export_for_visualization(max_nodes=50)
        print(f"\n✅ Export: {len(export_data['nodes'])} nodes, {len(export_data['links'])} links")
