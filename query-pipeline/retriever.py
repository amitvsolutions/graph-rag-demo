import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data-ingestion-pipeline'))

from db_managers import VectorDBManager, GraphDBManager
from embedding_manager import EmbeddingManager
from typing import List, Dict, Any
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HybridRetriever:
    """Retrieves information from both Vector DB and Graph DB"""
    
    def __init__(self, vector_db: VectorDBManager, graph_db: GraphDBManager, 
                 embedding_manager: EmbeddingManager):
        self.vector_db = vector_db
        self.graph_db = graph_db
        self.embedding_manager = embedding_manager
    
    def retrieve(self, query: str, top_k: int = 5, role: str = "user") -> Dict[str, Any]:
        """
        Retrieve relevant information from both vector and graph databases
        
        Args:
            query: User query
            top_k: Number of results to retrieve
            role: User role for filtering results
            
        Returns:
            Dictionary containing vector results and graph results
        """
        logger.info(f"Retrieving information for query: {query}")
        
        # Step 1: Generate query embedding
        logger.info("Generating query embedding...")
        query_embedding = self.embedding_manager.generate_single_embedding(query)
        
        # Step 2: Search Vector DB
        logger.info("Searching Vector DB...")
        vector_results = self.vector_db.search(
            query_vector=query_embedding,
            limit=top_k,
            role_filter=role if role != "admin" else None  # Admin can see all
        )
        
        # Extract relevant text chunks
        vector_contexts = []
        for result in vector_results:
            vector_contexts.append({
                'text': result.payload['text'],
                'score': result.score,
                'metadata': result.payload.get('metadata', {}),
                'source': result.payload.get('source', ''),
            })
        
        logger.info(f"Found {len(vector_contexts)} relevant chunks from Vector DB")
        
        # Step 3: Extract entities from query and vector results
        logger.info("Extracting entities from query and results...")
        entities = self._extract_entities_from_query(query)
        
        # Also extract entities from top results
        for ctx in vector_contexts[:3]:  # Top 3 results
            text_entities = self._extract_entities_from_text(ctx['text'])
            entities.extend(text_entities)
        
        # Remove duplicates
        entities = list(set(entities))
        logger.info(f"Extracted entities: {entities[:10]}")  # Show first 10
        
        # Step 4: Search Graph DB
        logger.info("Searching Graph DB...")
        graph_results = []
        if entities:
            graph_data = self.graph_db.search_entities(
                entity_names=entities,
                role_filter=role if role != "admin" else None
            )
            
            # Process graph results
            for record in graph_data:
                entity = record.get('e')
                relationship = record.get('r')
                connected = record.get('connected')
                
                if entity and connected:
                    graph_results.append({
                        'entity': dict(entity),
                        'relationship': dict(relationship) if relationship else None,
                        'connected_entity': dict(connected)
                    })
        
        logger.info(f"Found {len(graph_results)} relationships from Graph DB")
        
        return {
            'vector_results': vector_contexts,
            'graph_results': graph_results,
            'entities': entities
        }
    
    def _extract_entities_from_query(self, query: str) -> List[str]:
        """Extract potential entities from query"""
        # Simple capitalized word extraction
        capitalized_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        entities = re.findall(capitalized_pattern, query)
        return entities
    
    def _extract_entities_from_text(self, text: str) -> List[str]:
        """Extract entities from text"""
        capitalized_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        entities = re.findall(capitalized_pattern, text)
        # Filter common words
        common_words = {'The', 'This', 'That', 'These', 'Those', 'A', 'An', 'In', 
                       'On', 'At', 'To', 'For', 'As', 'By', 'From'}
        return [e for e in entities if e not in common_words]
