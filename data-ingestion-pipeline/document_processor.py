import re
from typing import List, Dict, Any, Tuple
from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Process documents for ingestion into RAG system"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def load_text_file(self, file_path: str) -> str:
        """Load text from a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error loading file {file_path}: {e}")
            raise
    
    def chunk_document(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Split document into chunks"""
        chunks = self.text_splitter.split_text(text)
        
        chunked_docs = []
        for idx, chunk in enumerate(chunks):
            chunk_id = self._generate_chunk_id(chunk, idx)
            chunked_docs.append({
                'id': chunk_id,
                'text': chunk,
                'metadata': {
                    **metadata,
                    'chunk_index': idx,
                    'total_chunks': len(chunks)
                },
                'chunk_id': chunk_id
            })
        
        logger.info(f"Document split into {len(chunks)} chunks")
        return chunked_docs
    
    def _generate_chunk_id(self, text: str, index: int) -> str:
        """Generate unique ID for a chunk"""
        hash_object = hashlib.md5(f"{text[:50]}{index}".encode())
        return hash_object.hexdigest()
    
    def extract_entities_simple(self, text: str) -> List[Dict[str, str]]:
        """Simple entity extraction using regex patterns"""
        entities = []
        
        # Extract capitalized phrases (potential entities)
        # This is a simple approach; for production, use spaCy or other NER tools
        capitalized_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        matches = re.findall(capitalized_pattern, text)
        
        # Remove duplicates and common words
        common_words = {'The', 'This', 'That', 'These', 'Those', 'A', 'An', 'In', 'On', 'At', 'To', 'For'}
        unique_entities = set(matches) - common_words
        
        for entity in unique_entities:
            entities.append({
                'name': entity,
                'type': self._classify_entity_type(entity)
            })
        
        return entities[:20]  # Limit to top 20 entities
    
    def _classify_entity_type(self, entity: str) -> str:
        """Simple entity type classification"""
        # This is a basic classifier; use NER models for better results
        if any(word in entity.lower() for word in ['company', 'corp', 'inc', 'llc']):
            return 'ORGANIZATION'
        elif len(entity.split()) == 1 and entity[0].isupper():
            return 'PERSON'
        else:
            return 'CONCEPT'
    
    def extract_relationships_simple(self, text: str, entities: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Extract simple relationships between entities"""
        relationships = []
        entity_names = [e['name'] for e in entities]
        
        # Simple co-occurrence based relationship extraction
        sentences = re.split(r'[.!?]', text)
        
        for sentence in sentences:
            entities_in_sentence = [e for e in entity_names if e in sentence]
            
            # Create relationships between entities in the same sentence
            for i, entity1 in enumerate(entities_in_sentence):
                for entity2 in entities_in_sentence[i+1:]:
                    relationships.append({
                        'source': entity1,
                        'target': entity2,
                        'type': 'CO_OCCURS_WITH'
                    })
        
        # Remove duplicates
        unique_rels = []
        seen = set()
        for rel in relationships:
            key = (rel['source'], rel['target'], rel['type'])
            if key not in seen:
                seen.add(key)
                unique_rels.append(rel)
        
        return unique_rels[:30]  # Limit relationships
    
    def extract_entities_advanced(self, text: str) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
        """
        Advanced entity extraction using spaCy (optional)
        Falls back to simple extraction if spaCy is not available
        """
        try:
            import spacy
            nlp = spacy.load("en_core_web_sm")
            doc = nlp(text[:10000])  # Limit text length for processing
            
            entities = []
            for ent in doc.ents:
                entities.append({
                    'name': ent.text,
                    'type': ent.label_
                })
            
            # Extract relationships based on dependency parsing
            relationships = []
            for sent in doc.sents:
                for token in sent:
                    if token.dep_ in ['nsubj', 'dobj'] and token.head.pos_ == 'VERB':
                        subject = token.text
                        verb = token.head.text
                        for child in token.head.children:
                            if child.dep_ in ['dobj', 'attr', 'prep']:
                                obj = child.text
                                relationships.append({
                                    'source': subject,
                                    'target': obj,
                                    'type': verb.upper()
                                })
            
            return entities[:20], relationships[:30]
        
        except ImportError:
            logger.warning("spaCy not available, using simple extraction")
            entities = self.extract_entities_simple(text)
            relationships = self.extract_relationships_simple(text, entities)
            return entities, relationships
