# Graph RAG System - Complete Implementation

A production-ready Graph RAG (Retrieval-Augmented Generation) system with separate Data Ingestion and Query pipelines, featuring role-based access control.

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    GRAPH RAG SYSTEM                          │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────┐      ┌──────────────────────┐    │
│  │ Data Ingestion       │      │ Query Pipeline       │    │
│  │ Pipeline             │      │                       │    │
│  │                      │      │                       │    │
│  │ 1. Load Documents    │      │ 1. User Query        │    │
│  │ 2. Chunk Text        │      │ 2. Generate Embedding│    │
│  │ 3. Generate Embeddings│     │ 3. Vector Search     │    │
│  │ 4. Extract Entities  │      │ 4. Graph Search      │    │
│  │ 5. Store in Vector DB│      │ 5. Build Context     │    │
│  │ 6. Store in Graph DB │      │ 6. LLM Response      │    │
│  └──────────────────────┘      └──────────────────────┘    │
│           │                              │                   │
│           │                              │                   │
│           ▼                              ▼                   │
│  ┌──────────────────┐          ┌──────────────────┐        │
│  │  Qdrant          │          │  Neo4j           │        │
│  │  (Vector DB)     │◄─────────┤  (Graph DB)      │        │
│  │                  │          │                  │        │
│  │  - Embeddings    │          │  - Entities      │        │
│  │  - Chunks        │          │  - Relationships │        │
│  │  - RBAC          │          │  - RBAC          │        │
│  └──────────────────┘          └──────────────────┘        │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

- **Python**: 3.8 or higher
- **Docker**: For running Qdrant and Neo4j
- **Docker Compose**: For managing containers
- **OpenAI API Key**: (Optional, for LLM responses - or use local models)

## 🚀 Quick Start Guide

### Step 1: Clone/Setup Project

```bash
cd graph-rag-demo
```

### Step 2: Start Database Containers

```bash
# Start Qdrant (Vector DB) and Neo4j (Graph DB)
docker-compose up -d

# Verify containers are running
docker ps

# You should see:
# - qdrant (ports 6333, 6334)
# - neo4j (ports 7474, 7687)
```

**Access Neo4j Browser**: http://localhost:7474
- Username: `neo4j`
- Password: `password123`

### Step 3: Configure Environment

```bash
# Copy template and edit
cp .env.template .env

# Edit .env file and add your OpenAI API key (or leave empty for testing)
nano .env
```

**.env configuration:**
```bash
OPENAI_API_KEY=sk-your-key-here  # Optional

# Database URLs (default values work with docker-compose)
QDRANT_HOST=localhost
QDRANT_PORT=6333
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123

# Model configuration
EMBEDDING_MODEL=all-MiniLM-L6-v2  # Local embedding model
LLM_MODEL=gpt-3.5-turbo           # Or gpt-4

# Role-based Access Control
ENABLE_RBAC=true
```

### Step 4: Install Dependencies

#### For Data Ingestion Pipeline:
```bash
cd data-ingestion-pipeline
pip install -r requirements.txt

# Optional: Install spaCy model for advanced entity extraction
python -m spacy download en_core_web_sm
```

#### For Query Pipeline:
```bash
cd ../query-pipeline
pip install -r requirements.txt
```

### Step 5: Run Data Ingestion Pipeline

```bash
cd ../data-ingestion-pipeline

# Ingest a single document
python ingestion_pipeline.py --file ../sample_data/ai_document.txt --role user

# Ingest all sample documents
python ingestion_pipeline.py --directory ../sample_data --role user

# Ingest with different roles
python ingestion_pipeline.py --file ../sample_data/climate_document.txt --role admin
```

**Expected Output:**
```
2024-02-13 10:00:00 - INFO - Initializing Data Ingestion Pipeline...
2024-02-13 10:00:01 - INFO - Pipeline initialized successfully!
2024-02-13 10:00:01 - INFO - Processing document: ../sample_data/ai_document.txt
2024-02-13 10:00:01 - INFO - Step 1: Loading and chunking document...
2024-02-13 10:00:01 - INFO - Created 8 chunks
2024-02-13 10:00:01 - INFO - Step 2: Generating embeddings...
2024-02-13 10:00:05 - INFO - Generated 8 embeddings
2024-02-13 10:00:05 - INFO - Step 3: Storing embeddings in Vector DB...
2024-02-13 10:00:05 - INFO - Added 8 documents to vector DB
2024-02-13 10:00:05 - INFO - Step 4: Extracting entities and relationships...
2024-02-13 10:00:06 - INFO - Extracted 15 entities and 12 relationships
2024-02-13 10:00:06 - INFO - Step 5: Storing graph data in Neo4j...
2024-02-13 10:00:06 - INFO - Added document node: abc-123-def
2024-02-13 10:00:07 - INFO - Graph data stored successfully
2024-02-13 10:00:07 - INFO - Document ingestion completed! Document ID: abc-123-def
```

### Step 6: Run Query Pipeline

#### Single Query Mode:
```bash
cd ../query-pipeline

# Basic query
python query_pipeline.py --query "What is artificial intelligence?" --role user

# Query with more results
python query_pipeline.py --query "Tell me about climate change" --top-k 10 --role user
```

#### Interactive Mode (Recommended for Demo):
```bash
python query_pipeline.py --interactive
```

**Interactive Mode Usage:**
```
============================================================
Graph RAG Query System - Interactive Mode
============================================================
Commands:
  - Type your question to query the system
  - Type 'role:admin' or 'role:user' or 'role:guest' to change role
  - Type 'quit' to exit
============================================================

[user] Query: What companies are working on AI?

------------------------------------------------------------
ANSWER:
------------------------------------------------------------
Based on the retrieved information, several major tech companies are 
working on AI including Google, Microsoft, and OpenAI. Google's DeepMind 
developed AlphaGo, and OpenAI created ChatGPT. These companies have made 
significant investments in AI research and development.

------------------------------------------------------------
STATISTICS:
  - Vector results: 5
  - Graph relationships: 8
  - Entities found: 12
  - Sources: ../sample_data/ai_document.txt
------------------------------------------------------------

[user] Query: role:admin

Role changed to: admin

[user] Query: quit
Goodbye!
```

## 🧪 Testing the System

### Test 1: Verify Vector Database

```bash
# Check Qdrant
curl http://localhost:6333/collections

# Expected: JSON showing "documents" collection
```

### Test 2: Verify Graph Database

Open Neo4j Browser: http://localhost:7474

Run Cypher query:
```cypher
// See all documents
MATCH (d:Document) RETURN d LIMIT 10;

// See all entities
MATCH (e:Entity) RETURN e.name, e.type LIMIT 20;

// See relationships
MATCH (e1:Entity)-[r]->(e2:Entity) 
RETURN e1.name, type(r), e2.name 
LIMIT 20;

// Visualize knowledge graph
MATCH (d:Document)-[:CONTAINS]->(e:Entity)-[r]-(connected)
RETURN d, e, r, connected
LIMIT 50;
```

### Test 3: Role-Based Access Control

```bash
# Ingest documents with different roles
cd data-ingestion-pipeline

python ingestion_pipeline.py --file ../sample_data/ai_document.txt --role user
python ingestion_pipeline.py --file ../sample_data/climate_document.txt --role admin

# Query as different roles
cd ../query-pipeline

# User can only see user-level documents
python query_pipeline.py --query "What is AI?" --role user

# Admin can see all documents
python query_pipeline.py --query "What is AI?" --role admin
```

### Test 4: End-to-End Workflow

```bash
# 1. Clean slate (optional)
docker-compose down -v
docker-compose up -d
sleep 10  # Wait for services to start

# 2. Ingest all sample data
cd data-ingestion-pipeline
python ingestion_pipeline.py --directory ../sample_data --role user

# 3. Test various queries
cd ../query-pipeline

python query_pipeline.py --query "Who are the godfathers of AI?" --role user
python query_pipeline.py --query "What solutions exist for climate change?" --role user
python query_pipeline.py --query "Which companies are working on space exploration?" --role user
python query_pipeline.py --query "How do neural networks work?" --role user
```

## 📊 Understanding the Output

### Query Response Structure

```json
{
  "query": "What is artificial intelligence?",
  "answer": "AI is a technology that enables computers to learn...",
  "context": "# Retrieved Context\n## Relevant Document Chunks:\n...",
  "retrieval_stats": {
    "vector_results_count": 5,
    "graph_results_count": 8,
    "entities_found": 12
  },
  "sources": ["../sample_data/ai_document.txt"]
}
```

### Vector Search Results
- **Chunks**: Text segments similar to query
- **Score**: Cosine similarity (0-1, higher is better)
- **Metadata**: Source, role, chunk index

### Graph Search Results
- **Entities**: Named entities from documents
- **Relationships**: Connections between entities
- **Type**: Relationship type (e.g., CO_OCCURS_WITH, RELATES_TO)

## 🎯 Demo Scenarios for Client

### Scenario 1: Knowledge Extraction
```bash
# Show how system extracts structured knowledge
python query_pipeline.py --interactive

Query: What organizations are mentioned in the documents?
Query: What are the relationships between Google and AI?
```

### Scenario 2: Role-Based Access
```bash
# Demonstrate access control
Query: role:user
Query: What can I access?
Query: role:admin
Query: What can I access now?
```

### Scenario 3: Multi-hop Reasoning
```bash
# Show graph traversal capabilities
Query: What companies work on both AI and space exploration?
Query: What connects renewable energy to technology companies?
```

### Scenario 4: Source Attribution
```bash
# Show transparency in answers
Query: What are the effects of climate change?
# System shows: answer + sources + confidence scores
```

## 🔧 Customization

### Add Custom Documents

```bash
# Create your own .txt files in sample_data/
echo "Your custom content here" > sample_data/my_document.txt

# Ingest it
cd data-ingestion-pipeline
python ingestion_pipeline.py --file ../sample_data/my_document.txt --role user
```

### Adjust Chunk Size

Edit `config.py`:
```python
CHUNK_SIZE = 500  # Smaller chunks for more granular search
CHUNK_OVERLAP = 100
```

### Use Different Embedding Models

Edit `.env`:
```bash
# Local models (free)
EMBEDDING_MODEL=all-MiniLM-L6-v2  # Fast, 384 dim
EMBEDDING_MODEL=all-mpnet-base-v2  # Better quality, 768 dim

# OpenAI models (requires API key)
EMBEDDING_MODEL=text-embedding-ada-002  # High quality, 1536 dim
```

### Advanced Entity Extraction

Install spaCy for better NER:
```bash
pip install spacy
python -m spacy download en_core_web_sm  # Small model
# or
python -m spacy download en_core_web_lg  # Large model (better accuracy)
```

## 🐛 Troubleshooting

### Issue: Containers not starting
```bash
# Check logs
docker-compose logs qdrant
docker-compose logs neo4j

# Restart
docker-compose restart
```

### Issue: Connection refused
```bash
# Wait for services to be ready
sleep 10

# Check if ports are available
netstat -an | grep 6333  # Qdrant
netstat -an | grep 7687  # Neo4j
```

### Issue: Import errors
```bash
# Ensure you're in the correct directory
cd data-ingestion-pipeline  # For ingestion
cd query-pipeline            # For queries

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Issue: No OpenAI API key
```bash
# System works without OpenAI but with limited LLM capabilities
# You'll get basic responses based on retrieved chunks
# To get full LLM responses, add API key to .env
```

### Issue: Embedding model download fails
```bash
# Models are cached in ~/.cache/torch/sentence_transformers/
# Delete cache and retry
rm -rf ~/.cache/torch/sentence_transformers/
# Run ingestion again
```

## 📈 Performance Optimization

### For Large Documents (>1000 pages)
- Increase chunk size to reduce number of chunks
- Use batch processing for embeddings
- Consider distributed vector database

### For Real-time Applications
- Use smaller embedding models (all-MiniLM-L6-v2)
- Reduce top_k parameter
- Implement caching for common queries

### For Production Deployment
- Use managed services (Pinecone, Weaviate for vectors)
- Implement connection pooling
- Add request queuing
- Use async processing

## 🔒 Security Considerations

1. **API Keys**: Never commit `.env` to version control
2. **Database Access**: Change default Neo4j password
3. **RBAC**: Implement proper authentication before deployment
4. **Input Validation**: Sanitize user queries
5. **Rate Limiting**: Add rate limits for production

## 📚 Project Structure

```
graph-rag-demo/
├── docker-compose.yml           # Database containers
├── config.py                    # Shared configuration
├── .env.template               # Environment template
├── data-ingestion-pipeline/
│   ├── requirements.txt
│   ├── ingestion_pipeline.py   # Main ingestion script
│   ├── db_managers.py          # Database connectors
│   ├── document_processor.py   # Text processing
│   └── embedding_manager.py    # Embedding generation
├── query-pipeline/
│   ├── requirements.txt
│   ├── query_pipeline.py       # Main query script
│   ├── retriever.py            # Hybrid retrieval
│   ├── context_builder.py      # Context formatting
│   └── llm_manager.py          # LLM interface
└── sample_data/
    ├── ai_document.txt
    ├── climate_document.txt
    └── space_document.txt
```

## 🎓 Key Features

✅ **Hybrid Retrieval**: Combines vector similarity and graph relationships  
✅ **Role-Based Access Control**: Admin/User/Guest permissions  
✅ **Entity Extraction**: Automatic knowledge graph creation  
✅ **Flexible Embeddings**: Local or API-based models  
✅ **Interactive Mode**: Easy testing and demos  
✅ **Source Attribution**: Transparent answer provenance  
✅ **Docker-based**: Easy setup and deployment  
✅ **Production-Ready**: Modular, scalable architecture  

## 🚀 Next Steps

1. **Add PDF Support**: Integrate PyPDF2 for PDF ingestion
2. **Implement Authentication**: Add user authentication system
3. **Build Web UI**: Create Flask/FastAPI frontend
4. **Add Monitoring**: Implement logging and metrics
5. **Scale Out**: Deploy to cloud (AWS, GCP, Azure)

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review logs: `docker-compose logs`
3. Verify database connectivity
4. Test with sample data first

## 📄 License

This is a demonstration project. Adapt as needed for your use case.

---

**Ready for your client demo! 🎉**

Run the interactive mode to showcase the system's capabilities in real-time.
