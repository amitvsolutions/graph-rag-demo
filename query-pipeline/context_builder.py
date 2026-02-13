from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ContextBuilder:
    """Builds context from vector and graph retrieval results"""
    
    def build_context(self, retrieval_results: Dict[str, Any], query: str) -> str:
        """
        Build a comprehensive context from retrieval results
        
        Args:
            retrieval_results: Results from hybrid retriever
            query: Original user query
            
        Returns:
            Formatted context string
        """
        vector_results = retrieval_results.get('vector_results', [])
        graph_results = retrieval_results.get('graph_results', [])
        entities = retrieval_results.get('entities', [])
        
        context_parts = []
        
        # Add header
        context_parts.append("# Retrieved Context\n")
        
        # Add vector search results
        if vector_results:
            context_parts.append("## Relevant Document Chunks:\n")
            for idx, result in enumerate(vector_results, 1):
                score = result.get('score', 0)
                text = result.get('text', '')
                source = result.get('source', 'Unknown')
                
                context_parts.append(f"\n### Chunk {idx} (Relevance: {score:.3f}):")
                context_parts.append(f"Source: {source}")
                context_parts.append(f"{text}\n")
        
        # Add graph search results
        if graph_results:
            context_parts.append("\n## Knowledge Graph Relationships:\n")
            
            # Group relationships
            relationships_text = []
            seen = set()
            
            for result in graph_results:
                entity = result.get('entity', {})
                relationship = result.get('relationship', {})
                connected = result.get('connected_entity', {})
                
                entity_name = entity.get('name', '')
                connected_name = connected.get('name', '')
                rel_type = relationship.get('type', 'RELATED') if relationship else 'RELATED'
                
                # Create relationship string
                rel_str = f"{entity_name} --[{rel_type}]--> {connected_name}"
                
                if rel_str not in seen:
                    seen.add(rel_str)
                    relationships_text.append(rel_str)
            
            if relationships_text:
                for rel in relationships_text[:15]:  # Limit to 15 relationships
                    context_parts.append(f"- {rel}")
        
        # Add extracted entities
        if entities:
            context_parts.append(f"\n## Key Entities Mentioned:")
            context_parts.append(f"{', '.join(entities[:20])}\n")  # Limit to 20 entities
        
        # Combine all parts
        full_context = "\n".join(context_parts)
        
        logger.info(f"Built context with {len(vector_results)} chunks and {len(graph_results)} graph relationships")
        
        return full_context
    
    def build_compact_context(self, retrieval_results: Dict[str, Any]) -> str:
        """Build a more compact context for token efficiency"""
        vector_results = retrieval_results.get('vector_results', [])
        graph_results = retrieval_results.get('graph_results', [])
        
        context_parts = []
        
        # Add top vector results
        context_parts.append("Relevant Information:")
        for idx, result in enumerate(vector_results[:3], 1):  # Top 3 only
            context_parts.append(f"{idx}. {result.get('text', '')}")
        
        # Add key relationships
        if graph_results:
            context_parts.append("\nRelated Concepts:")
            seen = set()
            rel_count = 0
            for result in graph_results:
                if rel_count >= 5:  # Limit to 5 relationships
                    break
                
                entity = result.get('entity', {})
                connected = result.get('connected_entity', {})
                rel_type = result.get('relationship', {}).get('type', 'relates to')
                
                entity_name = entity.get('name', '')
                connected_name = connected.get('name', '')
                
                rel_str = f"{entity_name} {rel_type} {connected_name}"
                if rel_str not in seen:
                    seen.add(rel_str)
                    context_parts.append(f"- {rel_str}")
                    rel_count += 1
        
        return "\n".join(context_parts)
