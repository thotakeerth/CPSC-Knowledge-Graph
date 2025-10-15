# CPSC Knowledge Graph Dashboard

A production-level Knowledge Graph system for Consumer Product Safety Commission regulations with **Azure OpenAI GPT-5** powered semantic extraction and interactive React visualization.

![Knowledge Graph Dashboard](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![React](https://img.shields.io/badge/React-18.2-61dafb)
![Azure](https://img.shields.io/badge/Azure-GPT--5-0078d4)

## Features

- **LLM-Powered Entity Extraction**: Automatically extract entities and relationships using Azure GPT-5
- **Interactive Graph Visualization**: D3.js-powered force-directed graph with zoom, drag, and explore
- **Semantic Relationships**: Discover connections between regulations, requirements, products, and hazards
- **Real-time Search**: Search entities by name, type, or content
- **REST API**: Comprehensive FastAPI backend with OpenAPI documentation
- **Production Architecture**: Clean separation of concerns, modular design inspired by Graphiti

## Architecture

```
knowledge-graph/
├── backend/
│   ├── core/              # Core graph engine
│   │   ├── entities.py    # Entity and relationship definitions
│   │   └── graph_builder.py  # Graph construction logic
│   ├── llm/               # LLM integration
│   │   └── llm_client.py  # Azure OpenAI GPT-5 client
│   └── api/               # REST API
│       └── server.py      # FastAPI server
├── frontend/              # React dashboard
│   ├── src/
│   │   ├── components/    # React components
│   │   └── services/      # API services
│   └── package.json
├── .env                   # Configuration (with your Azure credentials)
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- Azure OpenAI GPT-5 access (already configured in `.env`)

### Installation

#### Windows

```bash
# Run setup script
setup.bat

# Start backend (in one terminal)
start_backend.bat

# Start frontend (in another terminal)
start_frontend.bat
```

#### Linux/Mac

```bash
# Make scripts executable
chmod +x setup.sh start_backend.sh start_frontend.sh

# Run setup
./setup.sh

# Start backend (in one terminal)
./start_backend.sh

# Start frontend (in another terminal)
./start_frontend.sh
```

### Manual Setup

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies**:
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **Start the backend**:
   ```bash
   cd backend/api
   python server.py
   ```

5. **Start the frontend** (in a new terminal):
   ```bash
   cd frontend
   npm start
   ```

6. **Open the dashboard**: http://localhost:3000

## Azure GPT-5 Configuration

Configure your Azure OpenAI GPT-5 credentials in `.env`:

```env
AZURE_OPENAI_API_KEY=your_api_key_here
AZURE_OPENAI_ENDPOINT=your_azure_endpoint_here
AZURE_OPENAI_DEPLOYMENT=gpt-5-chat
```

See `.env.example` for a template.

### Using LLM for Entity Extraction

The system supports two modes:

1. **Rule-based extraction** (default, no API calls needed):
   ```python
   builder = GraphBuilder(use_llm=False)
   ```

2. **LLM-powered extraction** (uses Azure GPT-5):
   ```python
   from llm_client import LLMClient

   llm_client = LLMClient()  # Loads from .env
   builder = GraphBuilder(llm_client=llm_client, use_llm=True)
   ```

## API Documentation

Once the backend is running, visit:

- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000

### Key Endpoints

#### Graph Data
- `GET /api/graph/stats` - Get graph statistics
- `GET /api/graph/nodes` - Get all nodes
- `GET /api/graph/edges` - Get all edges
- `GET /api/graph/visualization` - Get graph data for visualization

#### Search & Query
- `POST /api/graph/search` - Search entities
- `GET /api/graph/entity/{id}` - Get entity details
- `GET /api/graph/neighbors/{id}` - Get entity neighbors

#### Graph Building
- `POST /api/graph/build` - Build/rebuild graph from database

### Example API Usage

```python
import requests

# Search for entities
response = requests.post('http://localhost:8000/api/graph/search', json={
    'query': 'flammability',
    'entity_type': 'requirement',
    'limit': 10
})
results = response.json()

# Get entity details
entity_id = 'reg_1610'
response = requests.get(f'http://localhost:8000/api/graph/entity/{entity_id}')
entity = response.json()

# Build graph with LLM
response = requests.post('http://localhost:8000/api/graph/build', json={
    'db_path': '../regulations.db',
    'limit': 100,
    'use_llm': True  # Enable Azure GPT-5 extraction
})
```

## Using the Dashboard

### 1. Overview Statistics
The dashboard displays:
- Total nodes and edges
- Average degree (connections per node)
- Graph density
- Entity type distribution

### 2. Interactive Graph Visualization
- **Click and drag** nodes to rearrange
- **Scroll** to zoom in/out
- **Click nodes** to view details
- **Hover** to see connections
- **Color by**: Entity type or degree

### 3. Search Panel
- Search by keywords
- Filter by entity type
- Click results to view in detail

### 4. Entity Details
- View properties and metadata
- See all relationships
- Explore connected entities

## LLM-Powered Features

### Entity Extraction

The Azure GPT-5 integration automatically extracts:

- **Regulations & Sections**: Identifies regulatory structures
- **Requirements**: Detects "shall", "must", "required" obligations
- **Products**: Extracts product categories and types
- **Hazards**: Identifies safety concerns
- **Standards**: Finds referenced testing standards
- **Organizations**: Detects regulatory authorities

### Relationship Detection

The LLM identifies:

- **Hierarchical**: contains, part_of, belongs_to
- **Semantic**: similar_to, related_to, references
- **Compliance**: requires, prohibits, regulates
- **Temporal**: supersedes, amends
- **Causal**: causes, mitigates

### Example: Automatic Extraction

```python
from llm_client import LLMClient, EntityExtractor

# Initialize
llm = LLMClient()
extractor = EntityExtractor(llm)

# Extract entities from text
text = """
Section 1610 establishes flammability standards for clothing textiles.
All manufacturers must comply with ASTM D6413 test methods.
"""

entities = extractor.extract_entities(text)
# Returns: [
#   {
#     "name": "Section 1610",
#     "type": "regulation",
#     "description": "Flammability standards for clothing textiles"
#   },
#   {
#     "name": "ASTM D6413",
#     "type": "standard",
#     "description": "Test method for flammability"
#   }
# ]

# Extract relationships
relationships = extractor.extract_relationships(text, entities)
# Returns: [
#   {
#     "source": "Section 1610",
#     "target": "ASTM D6413",
#     "type": "requires",
#     "confidence": 0.95
#   }
# ]
```

## Customization

### Adding Custom Entity Types

Edit `backend/core/entities.py`:

```python
class EntityType(str, Enum):
    REGULATION = "regulation"
    CUSTOM_TYPE = "custom_type"  # Add your type
```

### Custom Extraction Logic

Edit `backend/core/graph_builder.py`:

```python
def _extract_entities_custom(self, reg: Dict[str, Any], reg_id: str):
    # Add your custom extraction logic
    pass
```

### Styling the Dashboard

Edit `frontend/src/App.js` to customize colors and theme:

```javascript
const theme = createTheme({
  palette: {
    primary: { main: '#1976d2' },  // Change primary color
    secondary: { main: '#dc004e' }
  }
});
```

## Deployment

### Production Backend

```bash
# Install production server
pip install gunicorn

# Run with gunicorn
cd backend/api
gunicorn server:app --workers 4 --bind 0.0.0.0:8000
```

### Production Frontend

```bash
cd frontend
npm run build

# Serve build folder with nginx or any static server
```

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ ./backend/
COPY .env .

CMD ["python", "backend/api/server.py"]
```

## Troubleshooting

### Backend won't start

1. Check Python version: `python --version` (need 3.8+)
2. Verify virtual environment is activated
3. Check `.env` file exists with Azure credentials
4. Verify database path in `.env` is correct

### Frontend won't start

1. Check Node.js version: `node --version` (need 16+)
2. Delete `node_modules` and run `npm install` again
3. Check backend is running on port 8000

### LLM extraction fails

1. Verify Azure credentials in `.env` are correct
2. Check API key is not expired
3. Verify deployment name matches your Azure resource
4. Check Azure OpenAI endpoint URL

### Graph not loading

1. Check backend is running: http://localhost:8000/health
2. Verify database exists at path in `.env`
3. Check browser console for errors
4. Try rebuilding graph: `POST /api/graph/build`

## Performance Optimization

### Large Datasets

For datasets with 10,000+ nodes:

1. **Limit visualization nodes**:
   ```javascript
   fetchGraphData(500)  // Show only 500 nodes
   ```

2. **Use pagination**:
   ```python
   builder.build_from_database(db_path, limit=1000)
   ```

3. **Enable Neo4j** for production:
   - Install Neo4j: https://neo4j.com/download/
   - Update `.env` with Neo4j credentials
   - Uncomment Neo4j code in `graph_builder.py`

## Contributing

Contributions are welcome! Areas for improvement:

- Additional entity types and extraction patterns
- Advanced graph algorithms (PageRank, community detection)
- Neo4j integration for large-scale graphs
- Additional visualization layouts
- Export formats (GraphML, GEXF)
- Batch processing for large datasets

## License

This project is part of the CPSC Regulation Agent system.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Check backend logs for errors

## Architecture Inspiration

This system is inspired by [Graphiti](https://github.com/getzep/graphiti) and follows similar architectural patterns for knowledge graph construction and LLM integration.

---

**Built with Azure OpenAI GPT-5 | Powered by FastAPI & React | Inspired by Graphiti**
