from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from neo4j import GraphDatabase
from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorDBManager:
    """Manages Vector Database operations using Qdrant"""
    
    def __init__(self, host: str, port: int, collection_name: str, vector_size: int):
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = collection_name
        self.vector_size = vector_size
        self._initialize_collection()
    
    def _initialize_collection(self):
        """Initialize or recreate the collection"""
        try:
            collections = self.client.get_collections().collections
            collection_exists = any(col.name == self.collection_name for col in collections)
            
            if not collection_exists:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.info(f"Collection already exists: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error initializing collection: {e}")
            raise
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents with embeddings to vector database"""
        try:
            points = []
            for doc in documents:
                point = PointStruct(
                    id=doc['id'],
                    vector=doc['embedding'],
                    payload={
                        'text': doc['text'],
                        'metadata': doc.get('metadata', {}),
                        'role': doc.get('role', 'user'),
                        'source': doc.get('source', ''),
                        'chunk_id': doc.get('chunk_id', '')
                    }
                )
                points.append(point)
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            logger.info(f"Added {len(documents)} documents to vector DB")
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise
    
    def search(self, query_vector: List[float], limit: int = 5, role_filter: str = None):
        """Search for similar documents"""
        try:
            if role_filter:
                results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=limit,
                    query_filter={
                        "must": [
                            {
                                "key": "role",
                                "match": {"value": role_filter}
                            }
                        ]
                    }
                )
            else:
                results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=limit
                )
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            raise


class GraphDBManager:
    """Manages Graph Database operations using Neo4j"""
    
    def __init__(self, uri: str, user: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self._initialize_constraints()
    
    def close(self):
        """Close the database connection"""
        self.driver.close()
    
    def _initialize_constraints(self):
        """Create constraints and indexes"""
        with self.driver.session() as session:
            # Create constraints
            try:
                session.run("CREATE CONSTRAINT document_id IF NOT EXISTS FOR (d:Document) REQUIRE d.id IS UNIQUE")
                session.run("CREATE CONSTRAINT entity_name IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE")
                logger.info("Created database constraints")
            except Exception as e:
                logger.warning(f"Constraints may already exist: {e}")
    
    def add_document_node(self, doc_id: str, metadata: Dict[str, Any]):
        """Add a document node to the graph"""
        with self.driver.session() as session:
            query = """
            MERGE (d:Document {id: $doc_id})
            SET d.title = $title,
                d.source = $source,
                d.role = $role,
                d.created_at = datetime()
            RETURN d
            """
            session.run(
                query,
                doc_id=doc_id,
                title=metadata.get('title', ''),
                source=metadata.get('source', ''),
                role=metadata.get('role', 'user')
            )
            logger.info(f"Added document node: {doc_id}")
    
    def add_entities_and_relationships(self, doc_id: str, entities: List[Dict[str, Any]], 
                                      relationships: List[Dict[str, Any]]):
        """Add entities and their relationships to the graph"""
        with self.driver.session() as session:
            # Add entities
            for entity in entities:
                query = """
                MERGE (e:Entity {name: $name})
                SET e.type = $type,
                    e.role = $role
                WITH e
                MATCH (d:Document {id: $doc_id})
                MERGE (d)-[:CONTAINS]->(e)
                """
                session.run(
                    query,
                    name=entity['name'],
                    type=entity.get('type', 'UNKNOWN'),
                    role=entity.get('role', 'user'),
                    doc_id=doc_id
                )
            
            # Add relationships
            for rel in relationships:
                query = """
                MATCH (e1:Entity {name: $source})
                MATCH (e2:Entity {name: $target})
                MERGE (e1)-[r:RELATES_TO {type: $rel_type}]->(e2)
                SET r.role = $role
                """
                session.run(
                    query,
                    source=rel['source'],
                    target=rel['target'],
                    rel_type=rel.get('type', 'RELATED'),
                    role=rel.get('role', 'user')
                )
            
            logger.info(f"Added {len(entities)} entities and {len(relationships)} relationships")
    
    def search_entities(self, entity_names: List[str], role_filter: str = None):
        """Search for entities and their relationships"""
        with self.driver.session() as session:
            query = """
            MATCH (e:Entity)
            WHERE e.name IN $entity_names
            """
            
            if role_filter:
                query += " AND e.role = $role"
            
            query += """
            OPTIONAL MATCH (e)-[r]-(connected)
            RETURN e, r, connected
            LIMIT 50
            """
            
            params = {"entity_names": entity_names}
            if role_filter:
                params["role"] = role_filter
            
            result = session.run(query, **params)
            return list(result)
    
    def get_document_graph(self, doc_id: str):
        """Get the knowledge graph for a specific document"""
        with self.driver.session() as session:
            query = """
            MATCH (d:Document {id: $doc_id})-[:CONTAINS]->(e:Entity)
            OPTIONAL MATCH (e)-[r]-(connected:Entity)
            RETURN d, e, r, connected
            """
            result = session.run(query, doc_id=doc_id)
            return list(result)
