# Navigate to Project
> cd graph-rag-demo

# Start Docker Containers
> docker compose up -d

# Wait 30 seconds, then verify:
> docker ps
# You should see 2 containers: qdrant and neo4j

# Setup Python Environment
# Windows PowerShell
> py -3.11 -m venv venv
> venv\Scripts\activate

# OR if on Mac/Linux
python3 -m venv venv
source venv/bin/activate

# Install Dependencies
cd data-ingestion-pipeline
pip install -r requirements.txt

cd ../query-pipeline
pip install -r requirements.txt
cd ..

# Ingest Sample Data #
cd data-ingestion-pipeline
python ingestion_pipeline.py --directory ../sample_data --role user

# Check Data in Databases #
Check Vector DB (Qdrant):
Open in browser: http://localhost:6333/dashboard

Check Graph DB (Neo4j):
1. Open in browser: http://localhost:7474
2. Login:
         Username: neo4j
         Password: password123
3. In the query box at top, type:
   MATCH (d:Document)-[:CONTAINS]->(e:Entity)-[r]-(c:Entity)
   RETURN d, e, r, c LIMIT 50

4. Click the play button ▶️
5. You'll see a beautiful knowledge graph visualization! 🎨

6. Test Queries (BEST PART!)
   cd ../query-pipeline
        python query_pipeline.py --interactive

Now type these queries:
```
What is artificial intelligence?
What companies are working on AI?
Who are the godfathers of AI?
Tell me about climate change
quit

7. STOP Containers
docker-compose down
or 
docker compose down

If you start:  docker-compose up -d
the you should use: docker-compose down
