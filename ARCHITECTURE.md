# Graph RAG System Architecture

## System Overview

This Graph RAG (Retrieval-Augmented Generation) system combines vector-based semantic search with graph-based relationship discovery to provide enhanced, context-aware AI responses.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CLIENT INTERACTION LAYER                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌────────────────────┐                    ┌────────────────────┐           │
│  │  Document Upload   │                    │   User Query       │           │
│  │  (txt, pdf, etc)   │                    │   Interface        │           │
│  └─────────┬──────────┘                    └─────────┬──────────┘           │
│            │                                          │                      │
└────────────┼──────────────────────────────────────────┼──────────────────────┘
             │                                          │
             ▼                                          ▼
┌────────────────────────────┐            ┌────────────────────────────┐
│  DATA INGESTION PIPELINE   │            │    QUERY PIPELINE          │
├────────────────────────────┤            ├────────────────────────────┤
│                            │            │                            │
│  ┌──────────────────────┐ │            │  ┌──────────────────────┐ │
│  │ 1. Document Loader   │ │            │  │ 1. Query Processor   │ │
│  │    - Text extraction │ │            │  │    - Input validation│ │
│  │    - Format handling │ │            │  │    - Preprocessing   │ │
│  └──────────┬───────────┘ │            │  └──────────┬───────────┘ │
│             │              │            │             │              │
│             ▼              │            │             ▼              │
│  ┌──────────────────────┐ │            │  ┌──────────────────────┐ │
│  │ 2. Text Chunker      │ │            │  │ 2. Embedding Gen     │ │
│  │    - Semantic split  │ │            │  │    - Query embedding │ │
│  │    - Overlap mgmt    │ │            │  └──────────┬───────────┘ │
│  └──────────┬───────────┘ │            │             │              │
│             │              │            │             ▼              │
│             ▼              │            │  ┌──────────────────────┐ │
│  ┌──────────────────────┐ │            │  │ 3. Hybrid Retriever  │ │
│  │ 3. Embedding Manager │ │            │  │  ┌────────────────┐  │ │
│  │    - Local models    │ │            │  │  │ Vector Search  │  │ │
│  │    - API models      │ │            │  │  │ (Similarity)   │  │ │
│  └──────────┬───────────┘ │            │  │  └────────┬───────┘  │ │
│             │              │            │  │           │          │ │
│  ┌──────────┴───────────┐ │            │  │  ┌────────▼───────┐  │ │
│  │ 4. Entity Extractor  │ │            │  │  │ Graph Search   │  │ │
│  │    - NER (spaCy)     │ │            │  │  │ (Relationships)│  │ │
│  │    - Pattern matching│ │            │  │  └────────┬───────┘  │ │
│  └──────────┬───────────┘ │            │  └───────────┼──────────┘ │
│             │              │            │              │             │
│  ┌──────────┴───────────┐ │            │              ▼             │
│  │ 5. Relationship      │ │            │  ┌──────────────────────┐ │
│  │    Extractor         │ │            │  │ 4. Context Builder   │ │
│  │    - Co-occurrence   │ │            │  │    - Merge results   │ │
│  │    - Dependency parse│ │            │  │    - Rank & format   │ │
│  └──────────┬───────────┘ │            │  └──────────┬───────────┘ │
│             │              │            │             │              │
│             ▼              │            │             ▼              │
│  ┌──────────────────────┐ │            │  ┌──────────────────────┐ │
│  │ 6. Storage Manager   │ │            │  │ 5. LLM Manager       │ │
│  │    - Vector DB write │ │            │  │    - Prompt creation │ │
│  │    - Graph DB write  │ │            │  │    - Response gen    │ │
│  │    - RBAC tags       │ │            │  │    - Streaming       │ │
│  └──────────┬───────────┘ │            │  └──────────┬───────────┘ │
│             │              │            │             │              │
└─────────────┼──────────────┘            └─────────────┼──────────────┘
              │                                         │
              ▼                                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        STORAGE LAYER                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────────┐      ┌──────────────────────────┐    │
│  │  QDRANT (Vector DB)      │      │  NEO4J (Graph DB)        │    │
│  ├──────────────────────────┤      ├──────────────────────────┤    │
│  │                          │      │                          │    │
│  │  Collections:            │      │  Nodes:                  │    │
│  │  ├─ documents           │      │  ├─ Document             │    │
│  │  │  ├─ id               │      │  │  ├─ id                │    │
│  │  │  ├─ vector [384]     │◄─────┼──┤  ├─ title             │    │
│  │  │  ├─ text             │      │  │  ├─ source            │    │
│  │  │  ├─ metadata         │      │  │  └─ role              │    │
│  │  │  ├─ role             │      │  │                       │    │
│  │  │  └─ source           │      │  ├─ Entity              │    │
│  │                          │      │  │  ├─ name              │    │
│  │  Distance: COSINE        │      │  │  ├─ type              │    │
│  │  Dimension: 384          │      │  │  └─ role              │    │
│  │                          │      │                          │    │
│  │  Indexes:                │      │  Relationships:          │    │
│  │  ├─ Vector HNSW          │      │  ├─ CONTAINS            │    │
│  │  └─ Payload (role)       │      │  ├─ RELATES_TO          │    │
│  │                          │      │  ├─ CO_OCCURS_WITH      │    │
│  │  RBAC Filtering:         │      │  └─ [Dynamic types]     │    │
│  │  ├─ role=admin → all     │      │                          │    │
│  │  ├─ role=user → user     │      │  RBAC via Properties:    │    │
│  │  └─ role=guest → guest   │      │  └─ role property        │    │
│  │                          │      │                          │    │
│  └──────────────────────────┘      └──────────────────────────┘    │
│                                                                       │
└───────────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Ingestion Pipeline Flow

```
Document → Load → Chunk → Embed → Extract Entities → Store
                    ↓         ↓           ↓
                 (Text)  (Vectors)  (Entities +        ↓
                                   Relationships)      ↓
                                                        ↓
                    ┌───────────────┬──────────────────┘
                    ▼               ▼
              Vector DB         Graph DB
              (Qdrant)          (Neo4j)
```

### Query Pipeline Flow

```
User Query → Embed → Search Vector DB → Get Top-K Chunks
                ↓                            ↓
                └──→ Extract Entities ───────┤
                         ↓                    ↓
                         └─→ Search Graph DB ↓
                                  ↓           ↓
                         Get Relationships    │
                                  ↓           ↓
                         Merge & Build Context
                                  ↓
                         Generate Response (LLM)
                                  ↓
                         Return to User
```

## Component Details

### 1. Document Processor
**Purpose:** Prepare raw documents for ingestion

**Key Functions:**
- `load_text_file()`: Read document content
- `chunk_document()`: Split into semantic chunks
- `extract_entities_simple()`: Basic NER
- `extract_entities_advanced()`: spaCy-based NER
- `extract_relationships()`: Identify entity connections

**Configuration:**
- Chunk size: 1000 characters (configurable)
- Chunk overlap: 200 characters
- Entity limit: 20 per document
- Relationship limit: 30 per document

### 2. Embedding Manager
**Purpose:** Convert text to vector representations

**Supported Models:**
- Local: `all-MiniLM-L6-v2` (384d, fast)
- Local: `all-mpnet-base-v2` (768d, better)
- API: `text-embedding-ada-002` (1536d, OpenAI)

**Performance:**
- Local model: ~100 texts/second
- API model: Rate limited by provider

### 3. Vector Database (Qdrant)
**Purpose:** Fast similarity search

**Features:**
- HNSW indexing for speed
- Cosine similarity metric
- Payload filtering (RBAC)
- 99%+ recall rate

**Operations:**
- `create_collection()`: Initialize storage
- `upsert()`: Add/update vectors
- `search()`: Find similar vectors

### 4. Graph Database (Neo4j)
**Purpose:** Store and query relationships

**Schema:**
```
(Document {id, title, source, role})
    -[:CONTAINS]->
(Entity {name, type, role})
    -[:RELATES_TO {type}]->
(Entity)
```

**Query Patterns:**
- Entity retrieval: Find by name
- Relationship traversal: BFS/DFS
- Subgraph extraction: N-hop neighbors
- Pattern matching: Cypher queries

### 5. Hybrid Retriever
**Purpose:** Combine vector and graph search

**Algorithm:**
1. Embed user query
2. Search vector DB for top-K chunks
3. Extract entities from query + results
4. Search graph DB for entity relationships
5. Merge results with relevance scores

**Scoring:**
- Vector: Cosine similarity (0-1)
- Graph: Relationship count + depth
- Combined: Weighted average

### 6. Context Builder
**Purpose:** Format retrieval results for LLM

**Output Format:**
```
# Retrieved Context

## Relevant Document Chunks:
[Ranked chunks with sources]

## Knowledge Graph Relationships:
[Entity connections]

## Key Entities:
[Important mentions]
```

**Strategies:**
- Full context: Complete information
- Compact context: Token-efficient
- Structured: JSON/XML for parsing

### 7. LLM Manager
**Purpose:** Generate natural language responses

**Supported LLMs:**
- OpenAI: GPT-3.5, GPT-4
- Local: Ollama, LM Studio (extensible)

**Prompt Engineering:**
```
System: You are a helpful AI assistant...
Context: [Retrieved information]
Query: [User question]
Instructions: Answer using only context...
```

## Security & Access Control

### Role-Based Access Control (RBAC)

**Roles:**
- `admin`: Full access to all documents
- `user`: Access to user-level documents
- `guest`: Limited access

**Implementation:**
- Documents tagged with role during ingestion
- Queries filtered by user role
- Both vector and graph queries respect RBAC

**Example:**
```python
# Admin sees all
results = vector_db.search(query, role_filter=None)

# User sees only user documents
results = vector_db.search(query, role_filter="user")
```

## Scalability Considerations

### Horizontal Scaling
- **Vector DB**: Shard by collection
- **Graph DB**: Cluster Neo4j instances
- **Compute**: Distribute embedding generation

### Vertical Scaling
- Increase RAM for larger vector indices
- Use GPU for faster embeddings
- Add CPU cores for parallel processing

### Performance Optimization
- Cache frequent queries
- Batch embedding generation
- Index optimization
- Query result pagination

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Vector DB | Qdrant | latest | Embedding storage & search |
| Graph DB | Neo4j | 5.15.0 | Entity & relationship storage |
| Embedding | Sentence Transformers | 2.3.1 | Local embeddings |
| NER | spaCy | 3.7.2 | Entity extraction |
| LLM | OpenAI API | 1.6.1 | Response generation |
| Orchestration | Python | 3.8+ | Pipeline logic |
| Deployment | Docker Compose | 1.29+ | Container management |

## Extension Points

### Adding New Document Types
1. Implement loader in `document_processor.py`
2. Add file type detection
3. Extract text content
4. Process through existing pipeline

### Custom Embedding Models
1. Extend `EmbeddingManager` class
2. Implement `generate_embeddings()` method
3. Update configuration

### Advanced Entity Extraction
1. Train custom NER model
2. Integrate domain-specific entity types
3. Add to `extract_entities_advanced()`

### Alternative LLMs
1. Extend `LLMManager` class
2. Implement API integration
3. Update prompt templates

## Monitoring & Observability

### Key Metrics
- Query latency (p50, p95, p99)
- Embedding generation time
- Vector search time
- Graph traversal time
- LLM response time
- Memory usage
- Database size

### Logging
- Structured logs (JSON)
- Error tracking
- Performance profiling
- User query patterns

### Health Checks
- Database connectivity
- API availability
- Resource utilization
- Data quality metrics

## Deployment Architecture

### Development
```
Laptop/Desktop
├── Docker Desktop
│   ├── Qdrant container
│   └── Neo4j container
└── Python virtual environment
```

### Production
```
Cloud Infrastructure
├── Load Balancer
├── Application Servers (3+)
│   ├── Ingestion workers
│   └── Query workers
├── Database Cluster
│   ├── Qdrant (3 nodes)
│   └── Neo4j (3 nodes)
└── Monitoring Stack
    ├── Prometheus
    └── Grafana
```

## Best Practices

1. **Document Chunking**: Maintain semantic coherence
2. **Embedding Strategy**: Choose model based on domain
3. **Graph Design**: Model relationships meaningfully
4. **RBAC**: Apply principle of least privilege
5. **Error Handling**: Graceful degradation
6. **Testing**: Comprehensive unit and integration tests
7. **Documentation**: Keep updated with code changes

---

This architecture provides a solid foundation for production-grade Graph RAG systems while remaining flexible for customization and extension.
