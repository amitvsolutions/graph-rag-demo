# Testing Guide for Graph RAG System

## Pre-Demo Checklist

### 1. System Requirements Check
```bash
# Check Docker
docker --version
# Expected: Docker version 20.x or higher

# Check Docker Compose
docker-compose --version
# Expected: Docker Compose version 1.29.x or higher

# Check Python
python --version
# Expected: Python 3.8 or higher
```

### 2. Start Databases
```bash
cd /path/to/graph-rag-demo
docker-compose up -d

# Wait 20-30 seconds for services to start
sleep 30

# Verify containers are running
docker ps
```

**Expected Output:**
```
CONTAINER ID   IMAGE                  PORTS                              NAMES
abc123         qdrant/qdrant:latest   6333->6333, 6334->6334            qdrant
def456         neo4j:5.15.0           7474->7474, 7687->7687            neo4j
```

### 3. Verify Database Connectivity

**Test Qdrant:**
```bash
curl http://localhost:6333/collections
```
Expected: `{"result":{"collections":[]},"status":"ok","time":...}`

**Test Neo4j:**
- Open browser: http://localhost:7474
- Login with neo4j/password123
- Should see Neo4j Browser interface

## Test Scenarios

### Test 1: Data Ingestion - Single Document

```bash
cd data-ingestion-pipeline
source ../venv/bin/activate  # If using virtual environment

python ingestion_pipeline.py --file ../sample_data/ai_document.txt --role user
```

**Expected Results:**
- ✓ Document loaded and chunked (should create ~8 chunks)
- ✓ Embeddings generated (384-dimensional vectors)
- ✓ Data stored in Qdrant
- ✓ Entities extracted (~15 entities)
- ✓ Relationships created (~12 relationships)
- ✓ Graph data stored in Neo4j
- ✓ Document ID returned (UUID format)

**Verification:**
```bash
# Check Qdrant
curl http://localhost:6333/collections/documents

# Check Neo4j (in browser)
MATCH (d:Document) RETURN count(d)
MATCH (e:Entity) RETURN count(e)
```

### Test 2: Data Ingestion - Multiple Documents

```bash
python ingestion_pipeline.py --directory ../sample_data --role user
```

**Expected Results:**
- ✓ 3 documents ingested (ai_document, climate_document, space_document)
- ✓ ~24 total chunks created
- ✓ ~45 entities extracted
- ✓ ~36 relationships created

**Verification in Neo4j:**
```cypher
// Count documents
MATCH (d:Document) RETURN count(d) as total_documents

// Count entities
MATCH (e:Entity) RETURN count(e) as total_entities

// View sample entities
MATCH (e:Entity) RETURN e.name, e.type LIMIT 20

// View relationships
MATCH (e1:Entity)-[r]->(e2:Entity) 
RETURN e1.name, type(r), e2.name 
LIMIT 20
```

### Test 3: Query Pipeline - Single Query

```bash
cd ../query-pipeline
source ../venv/bin/activate

python query_pipeline.py --query "What is artificial intelligence?" --role user
```

**Expected Results:**
```
============================================================
QUERY RESULTS
============================================================

Query: What is artificial intelligence?

------------------------------------------------------------
ANSWER:
------------------------------------------------------------
Artificial Intelligence (AI) is a technology that enables computers 
to learn from data and perform tasks without explicit programming. 
It includes subfields like Machine Learning and Deep Learning, which 
use neural networks to achieve tasks such as image recognition and 
natural language processing. Major companies like Google, Microsoft, 
and OpenAI have made significant investments in AI research.

------------------------------------------------------------
CONTEXT:
------------------------------------------------------------
# Retrieved Context

## Relevant Document Chunks:

### Chunk 1 (Relevance: 0.847):
Source: ../sample_data/ai_document.txt
Artificial Intelligence (AI) has revolutionized the technology 
landscape in recent years. Machine Learning, a subset of AI, 
enables computers to learn from data without being explicitly 
programmed...

## Knowledge Graph Relationships:

- Google --[DEVELOPS]--> DeepMind
- OpenAI --[CREATES]--> ChatGPT
- Machine Learning --[SUBSET_OF]--> Artificial Intelligence

## Key Entities Mentioned:
Artificial Intelligence, Machine Learning, Google, OpenAI, DeepMind

------------------------------------------------------------
STATISTICS:
  - Vector results: 5
  - Graph relationships: 8
  - Entities found: 12
  - Sources: ../sample_data/ai_document.txt
============================================================
```

### Test 4: Interactive Query Mode

```bash
python query_pipeline.py --interactive
```

**Demo Queries to Try:**

1. **Basic Information Retrieval:**
   - "What is artificial intelligence?"
   - "Tell me about climate change"
   - "What is space exploration?"

2. **Entity-Focused Queries:**
   - "What companies are working on AI?"
   - "Who are the godfathers of AI?"
   - "What organizations focus on climate change?"

3. **Relationship Queries:**
   - "How is Google related to AI?"
   - "What's the connection between Tesla and renewable energy?"
   - "What technologies are used in space exploration?"

4. **Multi-hop Queries:**
   - "What connects AI and climate change?"
   - "Which technologies address environmental challenges?"

5. **Role Switching:**
   ```
   [user] Query: role:admin
   Role changed to: admin
   
   [admin] Query: What can I access?
   ```

### Test 5: Role-Based Access Control

```bash
# Ingest with different roles
cd ../data-ingestion-pipeline

python ingestion_pipeline.py --file ../sample_data/ai_document.txt --role user
python ingestion_pipeline.py --file ../sample_data/climate_document.txt --role admin

# Query as user (should only see user documents)
cd ../query-pipeline
python query_pipeline.py --query "What topics are available?" --role user

# Query as admin (should see all documents)
python query_pipeline.py --query "What topics are available?" --role admin
```

**Expected Behavior:**
- User role: Only retrieves chunks with role=user
- Admin role: Retrieves all chunks regardless of role
- Guest role: Only retrieves chunks with role=guest

### Test 6: Performance Testing

```bash
# Test with varying top_k values
python query_pipeline.py --query "What is AI?" --top-k 3
python query_pipeline.py --query "What is AI?" --top-k 10
python query_pipeline.py --query "What is AI?" --top-k 20
```

**Measure:**
- Response time
- Number of vector results
- Number of graph relationships found
- Context size

### Test 7: Edge Cases

```bash
# Empty query
python query_pipeline.py --query "" --role user
# Expected: Error handling or prompt for valid query

# Very long query
python query_pipeline.py --query "$(head -c 10000 < /dev/zero | tr '\0' 'a')" --role user
# Expected: Handles gracefully

# Special characters
python query_pipeline.py --query "What is AI? @#$%^&*()" --role user
# Expected: Processes normally

# Unknown topic
python query_pipeline.py --query "What is quantum teleportation?" --role user
# Expected: Returns "No relevant information found" or similar
```

## Validation Checks

### Check 1: Vector Database Integrity
```bash
curl http://localhost:6333/collections/documents | jq '.'
```

**Verify:**
- Collection exists
- Points count > 0
- Vector dimension = 384 (for all-MiniLM-L6-v2)

### Check 2: Graph Database Integrity

**In Neo4j Browser (http://localhost:7474):**

```cypher
// Check schema
CALL db.schema.visualization()

// Verify all nodes have required properties
MATCH (d:Document) 
WHERE d.id IS NULL OR d.role IS NULL
RETURN count(d) as invalid_documents
// Expected: 0

MATCH (e:Entity) 
WHERE e.name IS NULL
RETURN count(e) as invalid_entities
// Expected: 0

// Check for orphan entities (not connected to documents)
MATCH (e:Entity)
WHERE NOT (e)<-[:CONTAINS]-(:Document)
RETURN count(e) as orphan_entities
// Expected: 0 or very few

// Visualize sample graph
MATCH path = (d:Document)-[:CONTAINS]->(e:Entity)-[r]-(connected:Entity)
RETURN path
LIMIT 25
```

### Check 3: End-to-End Workflow

```bash
# Complete workflow test
cd data-ingestion-pipeline

# 1. Ingest
echo "Test document about neural networks" > ../sample_data/test.txt
python ingestion_pipeline.py --file ../sample_data/test.txt --role user

# 2. Query
cd ../query-pipeline
python query_pipeline.py --query "neural networks" --role user

# 3. Verify response contains info from test document
```

## Performance Benchmarks

### Expected Performance (on laptop with 16GB RAM):

| Operation | Duration | Notes |
|-----------|----------|-------|
| Single document ingestion | 5-15 seconds | Depends on document size |
| Embedding generation (10 chunks) | 2-5 seconds | Using local model |
| Vector search | <100ms | Fast retrieval |
| Graph search | <200ms | Depends on relationships |
| LLM response | 2-10 seconds | Depends on model and API |
| End-to-end query | 5-15 seconds | Total pipeline |

### Memory Usage:
- Qdrant: ~200-500 MB
- Neo4j: ~500 MB - 1 GB
- Python process: ~200-500 MB
- Total: ~1-2 GB

## Troubleshooting Tests

### Test: Database Connection
```bash
# Test Qdrant
python -c "from qdrant_client import QdrantClient; client = QdrantClient(host='localhost', port=6333); print('Qdrant OK')"

# Test Neo4j
python -c "from neo4j import GraphDatabase; driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'password123')); driver.verify_connectivity(); print('Neo4j OK')"
```

### Test: Embedding Generation
```bash
python -c "from sentence_transformers import SentenceTransformer; model = SentenceTransformer('all-MiniLM-L6-v2'); print('Embedding model OK')"
```

### Test: Import Paths
```bash
cd data-ingestion-pipeline
python -c "import sys; sys.path.append('..'); from config import Config; print('Config import OK')"
```

## Demo Script for Client

```bash
# 1. Show databases
echo "=== Databases Running ==="
docker ps

# 2. Show ingestion
echo -e "\n=== Ingesting Documents ==="
cd data-ingestion-pipeline
python ingestion_pipeline.py --file ../sample_data/ai_document.txt --role user

# 3. Visualize in Neo4j
echo -e "\n=== Open Neo4j Browser ==="
echo "URL: http://localhost:7474"
echo "Run: MATCH (d:Document)-[:CONTAINS]->(e)-[r]-(c) RETURN d,e,r,c LIMIT 50"

# 4. Interactive queries
echo -e "\n=== Starting Interactive Queries ==="
cd ../query-pipeline
python query_pipeline.py --interactive

# 5. Try these queries:
# - "What is artificial intelligence?"
# - "What companies work on AI?"
# - "role:admin" (to show RBAC)
# - "Who are the godfathers of AI?"
```

## Success Criteria

✅ **Data Ingestion:**
- All sample documents ingested without errors
- Correct number of chunks created
- Embeddings generated and stored
- Entities and relationships extracted
- Data visible in both Qdrant and Neo4j

✅ **Query Pipeline:**
- Queries return relevant results
- Vector search finds similar chunks
- Graph search finds related entities
- LLM generates coherent responses
- Sources are properly attributed

✅ **Role-Based Access:**
- Users see only authorized content
- Admins see all content
- Role filtering works correctly

✅ **Performance:**
- Queries complete in <15 seconds
- System stable under multiple queries
- No memory leaks or crashes

## Cleanup After Demo

```bash
# Stop and remove containers
docker-compose down

# Remove volumes (deletes all data)
docker-compose down -v

# Remove virtual environment
rm -rf venv

# Keep sample data and code for future use
```

---

**Ready to impress your client! 🚀**
