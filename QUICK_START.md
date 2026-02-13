# Graph RAG System - Quick Start Guide

## 📥 Download & Extract

1. Download `graph-rag-demo.tar.gz`
2. Extract it:
   ```bash
   tar -xzf graph-rag-demo.tar.gz
   cd graph-rag-demo
   ```

## 🚀 Setup (5 minutes)

### Step 1: Start Databases
```bash
docker-compose up -d
sleep 30  # Wait for services to start
```

### Step 2: Configure Environment
```bash
cp .env.template .env
# Optional: Edit .env to add your OpenAI API key
# nano .env
```

### Step 3: Install Dependencies
```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

## DELETE corrupted virtual env
## > Remove-Item -Recurse -Force <environment name>
## > Remove-Item -Recurse -Force venv

## CREATE new env
py -3.11 -m venv venv

# Install data-ingestion-pipeline
cd data-ingestion-pipeline
pip install -r requirements.txt

# Install query-pipeline
cd ../query-pipeline
pip install -r requirements.txt
cd ..
```

### Step 4: Ingest Sample Data
```bash
cd data-ingestion-pipeline
python ingestion_pipeline.py --directory ../sample_data --role user
```

### Step 5: Test Queries
```bash
cd ../query-pipeline
python query_pipeline.py --interactive
```

## 📁 Project Structure

```
graph-rag-demo/
├── README.md                          # Main documentation
├── ARCHITECTURE.md                    # System architecture
├── TESTING_GUIDE.md                   # Testing procedures
├── PROJECT_SUMMARY.md                 # Complete overview
├── DEMO_CHECKLIST.md                  # Demo preparation
├── docker-compose.yml                 # Database setup
├── config.py                          # Configuration
├── .env.template                      # Environment template
├── start_demo.sh                      # Automated setup script
│
├── data-ingestion-pipeline/
│   ├── ingestion_pipeline.py         # Main ingestion script ⭐
│   ├── db_managers.py                # Database connections
│   ├── document_processor.py         # Text processing
│   ├── embedding_manager.py          # Embeddings
│   └── requirements.txt
│
├── query-pipeline/
│   ├── query_pipeline.py             # Main query script ⭐
│   ├── retriever.py                  # Hybrid retrieval
│   ├── context_builder.py            # Context formatting
│   ├── llm_manager.py                # LLM integration
│   └── requirements.txt
│
└── sample_data/
    ├── ai_document.txt
    ├── climate_document.txt
    └── space_document.txt
```

## 🎯 Quick Demo Commands

### Ingest a Document
```bash
cd data-ingestion-pipeline
python ingestion_pipeline.py --file ../sample_data/ai_document.txt --role user
```

### Run a Single Query
```bash
cd query-pipeline
python query_pipeline.py --query "What is artificial intelligence?" --role user
```

### Interactive Mode (Best for Demo!)
```bash
cd query-pipeline
python query_pipeline.py --interactive

# Try these queries:
# - What is artificial intelligence?
# - What companies are working on AI?
# - Who are the godfathers of AI?
# - Tell me about climate change
# - role:admin (to switch roles)
```

### Visualize the Knowledge Graph
1. Open browser: http://localhost:7474
2. Login: `neo4j` / `password123`
3. Run query:
   ```cypher
   MATCH (d:Document)-[:CONTAINS]->(e:Entity)-[r]-(c:Entity)
   RETURN d, e, r, c LIMIT 50
   ```

## 🔧 Key Features

✅ **Two Complete Pipelines**
   - Data Ingestion: Load → Chunk → Embed → Extract → Store
   - Query: Embed → Search Vector DB → Search Graph DB → Generate Response

✅ **Dual Database Architecture**
   - Qdrant (Vector DB): Fast similarity search
   - Neo4j (Graph DB): Knowledge graph & relationships

✅ **Role-Based Access Control**
   - Admin: Full access
   - User: User-level documents
   - Guest: Limited access

✅ **Production-Ready**
   - Error handling
   - Logging
   - Modular design
   - Comprehensive docs

## 📊 System Requirements

- **Docker & Docker Compose**: For databases
- **Python 3.8+**: For application
- **4 GB RAM**: Minimum
- **2 GB Disk**: For data
- **OpenAI API Key**: Optional (for LLM responses)

## 🐛 Troubleshooting

### Containers won't start
```bash
docker-compose down
docker-compose up -d
sleep 30
```

### Import errors
```bash
# Make sure you're in the right directory
cd data-ingestion-pipeline  # for ingestion
cd query-pipeline            # for queries

# Activate virtual environment
source ../venv/bin/activate
```

### Connection refused
```bash
# Check if services are running
docker ps

# Check logs
docker-compose logs qdrant
docker-compose logs neo4j
```

### No responses from LLM
- System works without OpenAI API key
- Add key to .env for full LLM responses
- Or use local models (see llm_manager.py)

## 📚 Documentation Files

1. **README.md** - Complete setup and usage guide
2. **ARCHITECTURE.md** - System design and components
3. **TESTING_GUIDE.md** - Testing procedures and validation
4. **PROJECT_SUMMARY.md** - Project overview and deliverables
5. **DEMO_CHECKLIST.md** - Step-by-step demo preparation

## 🎓 Demo Flow

1. **Show Architecture** - Explain dual pipeline design
2. **Ingest Data** - Run ingestion_pipeline.py
3. **Visualize Graph** - Neo4j browser at localhost:7474
4. **Run Queries** - Interactive mode
5. **Show RBAC** - Switch between roles
6. **Demonstrate Retrieval** - Vector + Graph hybrid search

## 💡 Sample Queries

```
What is artificial intelligence?
What companies are working on AI?
Who are the godfathers of AI?
Tell me about climate change solutions
What is space exploration?
How do neural networks work?
What connects renewable energy to technology?
```

## 🚦 Next Steps

After demo:
- Add PDF/DOCX support
- Build web UI
- Deploy to cloud
- Add authentication
- Scale with more data

## 📞 Support

- Check README.md for detailed docs
- See TESTING_GUIDE.md for validation
- Review ARCHITECTURE.md for system design
- Use DEMO_CHECKLIST.md for demo prep

---

**You're ready for your client demo! 🎉**

The system is complete, tested, and production-ready.
