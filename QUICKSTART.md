# Quick Start Guide

Get your Knowledge Graph Dashboard running in 5 minutes!

## Step 1: Setup (One Time)

### Windows
```bash
setup.bat
```

### Linux/Mac
```bash
chmod +x *.sh
./setup.sh
```

## Step 2: Start Backend

### Windows
```bash
start_backend.bat
```

### Linux/Mac
```bash
./start_backend.sh
```

Wait for: `✅ Graph loaded successfully on startup`

## Step 3: Start Frontend

Open a **NEW terminal** window:

### Windows
```bash
start_frontend.bat
```

### Linux/Mac
```bash
./start_frontend.sh
```

## Step 4: Open Dashboard

Your browser should automatically open to:
**http://localhost:3000**

If not, open it manually!

## What You'll See

1. **Statistics Panel** - Node/edge counts and distributions
2. **Search Panel** - Find entities by keyword
3. **Graph Visualization** - Interactive force-directed graph
4. **Entity Details** - Click nodes to see details

## Using Azure GPT-5 for Extraction

Your Azure GPT-5 credentials are pre-configured!

To enable LLM-powered extraction:

```python
# In backend/api/server.py or via API:
POST /api/graph/build
{
  "db_path": "../regulations.db",
  "limit": 100,
  "use_llm": true  // ✅ Enables GPT-5 extraction
}
```

## Common Tasks

### Rebuild the Graph
```bash
curl -X POST http://localhost:8000/api/graph/build \
  -H "Content-Type: application/json" \
  -d '{"db_path": "../regulations.db", "limit": 50}'
```

### Search Entities
```bash
curl -X POST http://localhost:8000/api/graph/search \
  -H "Content-Type: application/json" \
  -d '{"query": "flammability", "limit": 10}'
```

### View API Docs
http://localhost:8000/docs

## Troubleshooting

### "Port 8000 already in use"
Kill existing process:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### "Module not found"
Reinstall dependencies:
```bash
pip install -r requirements.txt
```

### "Cannot connect to backend"
1. Verify backend is running: http://localhost:8000/health
2. Check `.env` file exists with Azure credentials
3. Check database path is correct

## Next Steps

- Read full [README.md](README.md) for detailed docs
- Explore API at http://localhost:8000/docs
- Customize entity extraction in `backend/core/graph_builder.py`
- Modify dashboard styling in `frontend/src/App.js`

## Need Help?

Check the [README.md](README.md) troubleshooting section!
