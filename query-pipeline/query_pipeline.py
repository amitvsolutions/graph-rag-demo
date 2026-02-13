import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data-ingestion-pipeline'))

from config import Config
from db_managers import VectorDBManager, GraphDBManager
from embedding_manager import EmbeddingManager
from retriever import HybridRetriever
from context_builder import ContextBuilder
from llm_manager import LLMManager
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class QueryPipeline:
    """Main query pipeline for Graph RAG system"""
    
    def __init__(self, config: Config = None):
        if config is None:
            config = Config()
        
        self.config = config
        
        logger.info("Initializing Query Pipeline...")
        
        # Initialize embedding manager
        self.embedding_manager = EmbeddingManager(
            model_name=config.EMBEDDING_MODEL
        )
        
        # Initialize database managers
        self.vector_db = VectorDBManager(
            host=config.QDRANT_HOST,
            port=config.QDRANT_PORT,
            collection_name=config.QDRANT_COLLECTION,
            vector_size=self.embedding_manager.get_embedding_dimension()
        )
        
        self.graph_db = GraphDBManager(
            uri=config.NEO4J_URI,
            user=config.NEO4J_USER,
            password=config.NEO4J_PASSWORD
        )
        
        # Initialize retriever
        self.retriever = HybridRetriever(
            vector_db=self.vector_db,
            graph_db=self.graph_db,
            embedding_manager=self.embedding_manager
        )
        
        # Initialize context builder
        self.context_builder = ContextBuilder()
        
        # Initialize LLM manager
        if config.OPENAI_API_KEY:
            self.llm_manager = LLMManager(
                api_key=config.OPENAI_API_KEY,
                model_name=config.LLM_MODEL
            )
        else:
            logger.warning("No OpenAI API key provided. LLM responses will be limited.")
            self.llm_manager = None
        
        logger.info("Query Pipeline initialized successfully!")
    
    def query(self, query: str, top_k: int = 5, role: str = "user", 
              compact_context: bool = False) -> Dict[str, Any]:
        """
        Process a query through the complete RAG pipeline
        
        Args:
            query: User query
            top_k: Number of results to retrieve
            role: User role for access control
            compact_context: Use compact context format
            
        Returns:
            Dictionary containing answer and supporting information
        """
        try:
            logger.info(f"\n{'='*60}")
            logger.info(f"Processing query: {query}")
            logger.info(f"Role: {role}")
            logger.info(f"{'='*60}\n")
            
            # Step 1: Retrieve relevant information
            logger.info("STEP 1: Retrieving information from Vector DB and Graph DB...")
            retrieval_results = self.retriever.retrieve(
                query=query,
                top_k=top_k,
                role=role
            )
            
            # Step 2: Build context
            logger.info("STEP 2: Building context from retrieved information...")
            if compact_context:
                context = self.context_builder.build_compact_context(retrieval_results)
            else:
                context = self.context_builder.build_context(retrieval_results, query)
            
            logger.info(f"Context length: {len(context)} characters")
            
            # Step 3: Generate response using LLM
            logger.info("STEP 3: Generating response using LLM...")
            if self.llm_manager:
                answer = self.llm_manager.generate_response(
                    query=query,
                    context=context
                )
            else:
                answer = self._generate_fallback_response(query, retrieval_results)
            
            logger.info("Response generated successfully!\n")
            
            # Prepare response
            response = {
                'query': query,
                'answer': answer,
                'context': context,
                'retrieval_stats': {
                    'vector_results_count': len(retrieval_results.get('vector_results', [])),
                    'graph_results_count': len(retrieval_results.get('graph_results', [])),
                    'entities_found': len(retrieval_results.get('entities', []))
                },
                'sources': self._extract_sources(retrieval_results)
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            raise
    
    def _generate_fallback_response(self, query: str, retrieval_results: Dict[str, Any]) -> str:
        """Generate a simple response when LLM is not available"""
        vector_results = retrieval_results.get('vector_results', [])
        
        if not vector_results:
            return "I couldn't find any relevant information to answer your query."
        
        # Simple response based on top result
        top_result = vector_results[0]
        response = f"""Based on the available information:

{top_result.get('text', '')}

(Note: This is a simplified response. For better answers, configure an LLM with an OpenAI API key.)
"""
        return response
    
    def _extract_sources(self, retrieval_results: Dict[str, Any]) -> list:
        """Extract unique sources from retrieval results"""
        sources = set()
        for result in retrieval_results.get('vector_results', []):
            source = result.get('source', '')
            if source:
                sources.add(source)
        return list(sources)
    
    def interactive_query(self):
        """Interactive query mode"""
        print("\n" + "="*60)
        print("Graph RAG Query System - Interactive Mode")
        print("="*60)
        print("Commands:")
        print("  - Type your question to query the system")
        print("  - Type 'role:admin' or 'role:user' or 'role:guest' to change role")
        print("  - Type 'quit' to exit")
        print("="*60 + "\n")
        
        current_role = "user"
        
        while True:
            try:
                user_input = input(f"\n[{current_role}] Query: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() == 'quit':
                    print("Goodbye!")
                    break
                
                # Check for role change
                if user_input.lower().startswith('role:'):
                    new_role = user_input.split(':')[1].strip()
                    if new_role in ['admin', 'user', 'guest']:
                        current_role = new_role
                        print(f"Role changed to: {current_role}")
                    else:
                        print("Invalid role. Use: admin, user, or guest")
                    continue
                
                # Process query
                result = self.query(user_input, role=current_role)
                
                # Display results
                print("\n" + "-"*60)
                print("ANSWER:")
                print("-"*60)
                print(result['answer'])
                print("\n" + "-"*60)
                print("STATISTICS:")
                print(f"  - Vector results: {result['retrieval_stats']['vector_results_count']}")
                print(f"  - Graph relationships: {result['retrieval_stats']['graph_results_count']}")
                print(f"  - Entities found: {result['retrieval_stats']['entities_found']}")
                if result['sources']:
                    print(f"  - Sources: {', '.join(result['sources'])}")
                print("-"*60)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
    
    def close(self):
        """Close database connections"""
        self.graph_db.close()
        logger.info("Query Pipeline closed")


def main():
    """Main function for testing the query pipeline"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Query Pipeline for Graph RAG')
    parser.add_argument('--query', type=str, help='Query to process')
    parser.add_argument('--role', type=str, default='user',
                       choices=['admin', 'user', 'guest'],
                       help='User role for access control')
    parser.add_argument('--interactive', action='store_true',
                       help='Start interactive query mode')
    parser.add_argument('--top-k', type=int, default=5,
                       help='Number of results to retrieve')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = QueryPipeline()
    
    try:
        if args.interactive:
            # Interactive mode
            pipeline.interactive_query()
        
        elif args.query:
            # Single query mode
            result = pipeline.query(args.query, top_k=args.top_k, role=args.role)
            
            print("\n" + "="*60)
            print("QUERY RESULTS")
            print("="*60)
            print(f"\nQuery: {result['query']}")
            print(f"\n{'-'*60}")
            print("ANSWER:")
            print(f"{'-'*60}")
            print(result['answer'])
            print(f"\n{'-'*60}")
            print("CONTEXT:")
            print(f"{'-'*60}")
            print(result['context'])
            print(f"\n{'-'*60}")
            print("STATISTICS:")
            print(f"  - Vector results: {result['retrieval_stats']['vector_results_count']}")
            print(f"  - Graph relationships: {result['retrieval_stats']['graph_results_count']}")
            print(f"  - Entities found: {result['retrieval_stats']['entities_found']}")
            if result['sources']:
                print(f"  - Sources: {', '.join(result['sources'])}")
            print("="*60)
        
        else:
            print("Please provide either --query or --interactive flag")
            parser.print_help()
    
    finally:
        pipeline.close()


if __name__ == "__main__":
    main()
