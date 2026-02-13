from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMManager:
    """Manages LLM interactions for response generation"""
    
    def __init__(self, api_key: str, model_name: str = "gpt-3.5-turbo"):
        """
        Initialize LLM manager
        
        Args:
            api_key: OpenAI API key
            model_name: Name of the model to use
        """
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            self.model_name = model_name
            logger.info(f"LLM Manager initialized with model: {model_name}")
        except ImportError:
            logger.error("OpenAI library not installed")
            raise
    
    def generate_response(self, query: str, context: str, 
                         temperature: float = 0.7,
                         max_tokens: int = 500) -> str:
        """
        Generate response using LLM with retrieved context
        
        Args:
            query: User query
            context: Retrieved context
            temperature: LLM temperature
            max_tokens: Maximum tokens in response
            
        Returns:
            Generated response
        """
        try:
            # Create system prompt
            system_prompt = """You are a helpful AI assistant that answers questions based on the provided context.
            
Your task is to:
1. Answer the user's question using ONLY the information from the provided context
2. If the context doesn't contain enough information to answer, say so clearly
3. Cite specific information from the context when possible
4. Be concise but comprehensive
5. If you find relevant relationships or connections in the knowledge graph, mention them

Guidelines:
- Do not make up information not present in the context
- If uncertain, express your uncertainty
- Provide specific examples from the context when available
"""
            
            # Create user prompt
            user_prompt = f"""Context:
{context}

Question: {query}

Please provide a comprehensive answer based on the above context."""
            
            # Generate response
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            answer = response.choices[0].message.content
            logger.info("Generated response successfully")
            
            return answer
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    def generate_streaming_response(self, query: str, context: str):
        """Generate streaming response"""
        try:
            system_prompt = """You are a helpful AI assistant that answers questions based on the provided context.
Answer based ONLY on the provided context. Be concise and accurate."""
            
            user_prompt = f"""Context:
{context}

Question: {query}

Answer:"""
            
            stream = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"Error in streaming response: {e}")
            raise


class LocalLLMManager:
    """
    Alternative LLM manager for local models (e.g., using Ollama)
    This is a placeholder - implement based on your local LLM setup
    """
    
    def __init__(self, model_name: str = "llama2"):
        self.model_name = model_name
        logger.info(f"Local LLM Manager initialized (placeholder)")
        logger.warning("Local LLM support requires additional setup (e.g., Ollama)")
    
    def generate_response(self, query: str, context: str, **kwargs) -> str:
        """Generate response using local LLM"""
        # Placeholder implementation
        # For actual implementation, integrate with Ollama or other local LLM frameworks
        
        response = f"""[Local LLM Response - Not Implemented]
        
To use local LLMs, please:
1. Install Ollama or similar framework
2. Implement the integration in this class
3. Update the generate_response method

Query: {query}
Context available: {len(context)} characters
"""
        return response
