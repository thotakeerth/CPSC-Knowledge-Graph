#!/usr/bin/env python3
"""
FastAPI Server for Knowledge Graph Dashboard
Provides REST API endpoints for graph operations and visualization
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path
import sys

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent / "core"))
sys.path.append(str(Path(__file__).parent.parent / "llm"))

from entities import EntityType, RelationType
from graph_builder import GraphBuilder
from llm_client import LLMClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="CPSC Knowledge Graph API",
    description="API for Consumer Product Safety Commission Regulation Knowledge Graph",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global graph builder instance
graph_builder: Optional[GraphBuilder] = None


# Pydantic models for API
class GraphStats(BaseModel):
    total_nodes: int
    total_edges: int
    nodes_by_type: Dict[str, int]
    avg_degree: float
    max_degree: int
    density: float


class EntityData(BaseModel):
    id: str
    name: str
    entity_type: str
    description: str
    properties: Dict[str, Any]


class RelationshipData(BaseModel):
    id: str
    source_id: str
    target_id: str
    relation_type: str
    weight: float
    confidence: float
    context: str


class SearchQuery(BaseModel):
    query: str
    entity_type: Optional[str] = None
    limit: int = 20


class BuildGraphRequest(BaseModel):
    db_path: str
    limit: Optional[int] = None
    use_llm: bool = False


@app.on_event("startup")
async def startup_event():
    """Initialize graph on startup"""
    logger.info("🚀 Starting Knowledge Graph API server...")
    global graph_builder

    # Try to initialize with default database
    db_path = Path(__file__).parent.parent.parent.parent / "regulations.db"

    if db_path.exists():
        try:
            logger.info(f"📊 Loading graph from database: {db_path}")
            graph_builder = GraphBuilder(use_llm=False)
            graph_builder.build_from_database(str(db_path), limit=100)
            logger.info("✅ Graph loaded successfully on startup")
        except Exception as e:
            logger.error(f"❌ Failed to load graph on startup: {e}")
            graph_builder = GraphBuilder(use_llm=False)
    else:
        logger.warning(f"⚠️  Database not found at {db_path}, starting with empty graph")
        graph_builder = GraphBuilder(use_llm=False)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "CPSC Knowledge Graph API",
        "version": "1.0.0",
        "endpoints": {
            "stats": "/api/graph/stats",
            "nodes": "/api/graph/nodes",
            "edges": "/api/graph/edges",
            "visualization": "/api/graph/visualization",
            "search": "/api/graph/search",
            "entity": "/api/graph/entity/{entity_id}",
            "neighbors": "/api/graph/neighbors/{entity_id}",
            "build": "/api/graph/build"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "graph_loaded": graph_builder is not None and len(graph_builder.graph.nodes) > 0
    }


@app.get("/api/graph/stats", response_model=GraphStats)
async def get_graph_stats():
    """Get graph statistics"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    stats = graph_builder.graph.get_statistics()
    return GraphStats(**stats)


@app.get("/api/graph/nodes")
async def get_nodes(
    entity_type: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000)
):
    """Get nodes from the graph"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    try:
        if entity_type:
            # Get nodes of specific type
            etype = EntityType(entity_type)
            entities = graph_builder.graph.get_entities_by_type(etype)
        else:
            # Get all nodes
            entities = [node.entity for node in graph_builder.graph.nodes.values()]

        # Limit results
        entities = entities[:limit]

        return {
            "count": len(entities),
            "nodes": [entity.to_dict() for entity in entities]
        }

    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {entity_type}")


@app.get("/api/graph/edges")
async def get_edges(
    relation_type: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000)
):
    """Get edges from the graph"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    try:
        edges = list(graph_builder.graph.edges.values())

        # Filter by relation type
        if relation_type:
            rtype = RelationType(relation_type)
            edges = [e for e in edges if e.relation_type == rtype]

        # Limit results
        edges = edges[:limit]

        return {
            "count": len(edges),
            "edges": [edge.to_dict() for edge in edges]
        }

    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid relation type: {relation_type}")


@app.get("/api/graph/visualization")
async def get_visualization_data(max_nodes: int = Query(500, ge=10, le=2000)):
    """Get graph data formatted for D3.js visualization"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    viz_data = graph_builder.graph.export_for_visualization(max_nodes=max_nodes)
    return viz_data


@app.post("/api/graph/search")
async def search_graph(query: SearchQuery):
    """Search for entities in the graph"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    try:
        entity_type = EntityType(query.entity_type) if query.entity_type else None
        entities = graph_builder.graph.search_entities(query.query, entity_type)

        # Limit results
        entities = entities[:query.limit]

        return {
            "query": query.query,
            "count": len(entities),
            "results": [entity.to_dict() for entity in entities]
        }

    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {query.entity_type}")


@app.get("/api/graph/entity/{entity_id}")
async def get_entity(entity_id: str):
    """Get a specific entity by ID"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    entity = graph_builder.graph.get_entity(entity_id)

    if not entity:
        raise HTTPException(status_code=404, detail=f"Entity not found: {entity_id}")

    # Get relationships
    relationships = graph_builder.graph.get_relationships_for_entity(entity_id)

    return {
        "entity": entity.to_dict(),
        "relationships": [rel.to_dict() for rel in relationships],
        "neighbor_count": len(graph_builder.graph.get_neighbors(entity_id))
    }


@app.get("/api/graph/neighbors/{entity_id}")
async def get_neighbors(entity_id: str, limit: int = Query(10, ge=1, le=100)):
    """Get neighboring entities"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    entity = graph_builder.graph.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail=f"Entity not found: {entity_id}")

    neighbors = graph_builder.graph.get_neighbors(entity_id)[:limit]
    relationships = graph_builder.graph.get_relationships_for_entity(entity_id)

    return {
        "entity_id": entity_id,
        "entity_name": entity.name,
        "neighbor_count": len(neighbors),
        "neighbors": [n.to_dict() for n in neighbors],
        "relationships": [r.to_dict() for r in relationships]
    }


@app.post("/api/graph/build")
async def build_graph(request: BuildGraphRequest):
    """Build or rebuild the knowledge graph"""
    global graph_builder

    db_path = Path(request.db_path)
    if not db_path.exists():
        raise HTTPException(status_code=404, detail=f"Database not found: {request.db_path}")

    try:
        logger.info(f"🏗️ Building graph from {request.db_path} (limit: {request.limit})")

        # Initialize LLM client if requested
        llm_client = None
        if request.use_llm:
            try:
                llm_client = LLMClient()
                logger.info("✅ LLM client initialized")
            except Exception as e:
                logger.warning(f"⚠️  LLM initialization failed, using rule-based only: {e}")

        # Build graph
        graph_builder = GraphBuilder(llm_client=llm_client, use_llm=request.use_llm)
        graph_builder.build_from_database(request.db_path, limit=request.limit)

        stats = graph_builder.graph.get_statistics()

        return {
            "status": "success",
            "message": "Graph built successfully",
            "statistics": stats
        }

    except Exception as e:
        logger.error(f"❌ Graph building failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to build graph: {str(e)}")


@app.get("/api/entity-types")
async def get_entity_types():
    """Get list of available entity types"""
    return {
        "entity_types": [et.value for et in EntityType]
    }


@app.get("/api/relation-types")
async def get_relation_types():
    """Get list of available relation types"""
    return {
        "relation_types": [rt.value for rt in RelationType]
    }


@app.get("/api/graph/export")
async def export_graph(format: str = Query("json", regex="^(json|cypher)$")):
    """Export the entire graph"""
    if not graph_builder:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    if format == "json":
        return graph_builder.graph.to_dict()
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")


if __name__ == "__main__":
    import uvicorn

    print("🚀 Starting Knowledge Graph API Server...")
    print("📊 API Documentation: http://localhost:8000/docs")
    print("🔍 Interactive API: http://localhost:8000/redoc")

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
