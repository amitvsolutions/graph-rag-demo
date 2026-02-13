"""
Evaluation Metrics for Graph RAG System

This module provides comprehensive metrics including:
- Recall@K, Precision@K, F1@K
- Mean Reciprocal Rank (MRR)
- Normalized Discounted Cumulative Gain (NDCG)
- Latency metrics (P50, P95, P99)
- Answer quality metrics

Place this file in: query-pipeline/evaluation/
"""

import time
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
import json
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGMetrics:
    """Calculate various metrics for RAG system evaluation"""
    
    def __init__(self):
        self.query_latencies = []
        self.retrieval_latencies = []
        self.generation_latencies = []
        self.results_cache = []
    
    # ============================================================================
    # RETRIEVAL METRICS
    # ============================================================================
    
    def calculate_recall_at_k(self, retrieved_docs: List[str], 
                             relevant_docs: List[str], k: int = 5) -> float:
        """
        Calculate Recall@K - what percentage of relevant documents were retrieved
        
        Recall@K = (# relevant docs in top K) / (# total relevant docs)
        
        Args:
            retrieved_docs: List of retrieved document IDs (ordered by relevance)
            relevant_docs: List of known relevant document IDs
            k: Number of top results to consider
            
        Returns:
            Recall@K score (0-1)
        """
        if not relevant_docs:
            return 0.0
        
        top_k = retrieved_docs[:k]
        relevant_retrieved = len(set(top_k) & set(relevant_docs))
        
        recall = relevant_retrieved / len(relevant_docs)
        return recall
    
    def calculate_precision_at_k(self, retrieved_docs: List[str], 
                                 relevant_docs: List[str], k: int = 5) -> float:
        """
        Calculate Precision@K - what percentage of retrieved documents are relevant
        
        Precision@K = (# relevant docs in top K) / K
        
        Args:
            retrieved_docs: List of retrieved document IDs
            relevant_docs: List of known relevant document IDs
            k: Number of top results to consider
            
        Returns:
            Precision@K score (0-1)
        """
        if k == 0:
            return 0.0
        
        top_k = retrieved_docs[:k]
        relevant_retrieved = len(set(top_k) & set(relevant_docs))
        
        precision = relevant_retrieved / k
        return precision
    
    def calculate_f1_at_k(self, retrieved_docs: List[str], 
                         relevant_docs: List[str], k: int = 5) -> float:
        """
        Calculate F1@K - harmonic mean of Precision@K and Recall@K
        
        F1 = 2 * (Precision * Recall) / (Precision + Recall)
        """
        precision = self.calculate_precision_at_k(retrieved_docs, relevant_docs, k)
        recall = self.calculate_recall_at_k(retrieved_docs, relevant_docs, k)
        
        if precision + recall == 0:
            return 0.0
        
        f1 = 2 * (precision * recall) / (precision + recall)
        return f1
    
    def calculate_mrr(self, retrieved_docs: List[str], 
                     relevant_docs: List[str]) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR)
        
        MRR = 1 / (rank of first relevant document)
        
        Args:
            retrieved_docs: List of retrieved document IDs (ordered)
            relevant_docs: List of known relevant document IDs
            
        Returns:
            MRR score (0-1)
        """
        for rank, doc_id in enumerate(retrieved_docs, start=1):
            if doc_id in relevant_docs:
                return 1.0 / rank
        return 0.0
    
    def calculate_ndcg_at_k(self, retrieved_docs: List[str], 
                           relevant_docs: List[str], 
                           relevance_scores: Optional[Dict[str, float]] = None,
                           k: int = 5) -> float:
        """
        Calculate Normalized Discounted Cumulative Gain (NDCG@K)
        
        DCG@K = Σ (relevance / log2(rank + 1))
        NDCG@K = DCG@K / IDCG@K (ideal DCG)
        
        Args:
            retrieved_docs: List of retrieved document IDs
            relevant_docs: List of known relevant document IDs
            relevance_scores: Dict mapping doc_id to relevance score (0-1)
            k: Number of top results to consider
            
        Returns:
            NDCG@K score (0-1)
        """
        if not relevant_docs:
            return 0.0
        
        # If no relevance scores provided, use binary (1 for relevant, 0 for not)
        if relevance_scores is None:
            relevance_scores = {doc: 1.0 for doc in relevant_docs}
        
        # Calculate DCG
        dcg = 0.0
        for rank, doc_id in enumerate(retrieved_docs[:k], start=1):
            relevance = relevance_scores.get(doc_id, 0.0)
            dcg += relevance / np.log2(rank + 1)
        
        # Calculate Ideal DCG (sort by relevance)
        ideal_relevances = sorted([relevance_scores.get(doc, 0.0) 
                                  for doc in relevant_docs], reverse=True)
        idcg = 0.0
        for rank, relevance in enumerate(ideal_relevances[:k], start=1):
            idcg += relevance / np.log2(rank + 1)
        
        if idcg == 0:
            return 0.0
        
        ndcg = dcg / idcg
        return ndcg
    
    def calculate_map_at_k(self, retrieved_docs: List[str], 
                          relevant_docs: List[str], k: int = 5) -> float:
        """
        Calculate Mean Average Precision (MAP@K)
        
        MAP = (1/|relevant|) * Σ Precision@i for each relevant doc position
        """
        if not relevant_docs:
            return 0.0
        
        average_precision = 0.0
        relevant_count = 0
        
        for rank, doc_id in enumerate(retrieved_docs[:k], start=1):
            if doc_id in relevant_docs:
                relevant_count += 1
                precision_at_rank = relevant_count / rank
                average_precision += precision_at_rank
        
        if relevant_count == 0:
            return 0.0
        
        map_score = average_precision / len(relevant_docs)
        return map_score
    
    # ============================================================================
    # LATENCY METRICS
    # ============================================================================
    
    def record_latency(self, latency_ms: float, operation: str = 'query'):
        """Record latency for an operation"""
        if operation == 'query':
            self.query_latencies.append(latency_ms)
        elif operation == 'retrieval':
            self.retrieval_latencies.append(latency_ms)
        elif operation == 'generation':
            self.generation_latencies.append(latency_ms)
    
    def calculate_percentile_latency(self, percentile: int = 95, 
                                    operation: str = 'query') -> float:
        """
        Calculate Pth percentile latency (e.g., P95, P99)
        
        Args:
            percentile: Percentile to calculate (50, 95, 99)
            operation: Type of operation ('query', 'retrieval', 'generation')
            
        Returns:
            Latency in milliseconds
        """
        if operation == 'query':
            latencies = self.query_latencies
        elif operation == 'retrieval':
            latencies = self.retrieval_latencies
        elif operation == 'generation':
            latencies = self.generation_latencies
        else:
            return 0.0
        
        if not latencies:
            return 0.0
        
        return np.percentile(latencies, percentile)
    
    def get_latency_stats(self, operation: str = 'query') -> Dict[str, float]:
        """Get comprehensive latency statistics"""
        if operation == 'query':
            latencies = self.query_latencies
        elif operation == 'retrieval':
            latencies = self.retrieval_latencies
        elif operation == 'generation':
            latencies = self.generation_latencies
        else:
            return {}
        
        if not latencies:
            return {
                'count': 0,
                'mean': 0.0,
                'median': 0.0,
                'p95': 0.0,
                'p99': 0.0,
                'min': 0.0,
                'max': 0.0,
                'std': 0.0
            }
        
        return {
            'count': len(latencies),
            'mean': np.mean(latencies),
            'median': np.median(latencies),
            'p50': np.percentile(latencies, 50),
            'p95': np.percentile(latencies, 95),
            'p99': np.percentile(latencies, 99),
            'min': np.min(latencies),
            'max': np.max(latencies),
            'std': np.std(latencies)
        }
    
    # ============================================================================
    # ANSWER QUALITY METRICS
    # ============================================================================
    
    def calculate_answer_relevance(self, answer: str, expected_keywords: List[str]) -> float:
        """
        Calculate answer relevance based on keyword presence
        
        Simple metric: percentage of expected keywords found in answer
        """
        if not expected_keywords:
            return 1.0
        
        answer_lower = answer.lower()
        found_keywords = sum(1 for keyword in expected_keywords 
                           if keyword.lower() in answer_lower)
        
        relevance = found_keywords / len(expected_keywords)
        return relevance
    
    def calculate_answer_completeness(self, answer: str, 
                                     min_length: int = 50) -> float:
        """
        Calculate answer completeness based on length and structure
        
        Checks if answer is sufficiently detailed
        """
        if len(answer) < min_length:
            return len(answer) / min_length
        
        # Check for sentence structure
        has_multiple_sentences = len(answer.split('.')) > 2
        has_proper_length = len(answer) >= min_length
        
        score = 0.0
        if has_proper_length:
            score += 0.7
        if has_multiple_sentences:
            score += 0.3
        
        return min(score, 1.0)
    
    def calculate_context_precision(self, retrieved_chunks: List[Dict], 
                                   answer: str) -> float:
        """
        Calculate what percentage of retrieved chunks were actually used
        
        Estimates by checking if chunk content appears in answer
        """
        if not retrieved_chunks:
            return 0.0
        
        used_chunks = 0
        answer_lower = answer.lower()
        
        for chunk in retrieved_chunks:
            chunk_text = chunk.get('text', '').lower()
            # Check if any substantial phrase from chunk appears in answer
            words = chunk_text.split()[:20]  # Check first 20 words
            if any(word in answer_lower for word in words if len(word) > 4):
                used_chunks += 1
        
        precision = used_chunks / len(retrieved_chunks)
        return precision
    
    # ============================================================================
    # AGGREGATE METRICS
    # ============================================================================
    
    def evaluate_retrieval(self, retrieved_docs: List[str], 
                          relevant_docs: List[str],
                          k_values: List[int] = [1, 3, 5, 10]) -> Dict[str, Any]:
        """
        Comprehensive retrieval evaluation
        
        Returns all retrieval metrics for different K values
        """
        results = {
            'retrieved_count': len(retrieved_docs),
            'relevant_count': len(relevant_docs),
        }
        
        for k in k_values:
            results[f'recall@{k}'] = self.calculate_recall_at_k(retrieved_docs, relevant_docs, k)
            results[f'precision@{k}'] = self.calculate_precision_at_k(retrieved_docs, relevant_docs, k)
            results[f'f1@{k}'] = self.calculate_f1_at_k(retrieved_docs, relevant_docs, k)
            results[f'ndcg@{k}'] = self.calculate_ndcg_at_k(retrieved_docs, relevant_docs, k=k)
            results[f'map@{k}'] = self.calculate_map_at_k(retrieved_docs, relevant_docs, k)
        
        results['mrr'] = self.calculate_mrr(retrieved_docs, relevant_docs)
        
        return results
    
    def get_full_report(self) -> Dict[str, Any]:
        """Generate comprehensive metrics report"""
        report = {
            'latency_stats': {
                'query': self.get_latency_stats('query'),
                'retrieval': self.get_latency_stats('retrieval'),
                'generation': self.get_latency_stats('generation')
            },
            'total_queries': len(self.query_latencies)
        }
        
        return report
    
    def export_metrics(self, filepath: str):
        """Export metrics to JSON file"""
        report = self.get_full_report()
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)
        logger.info(f"Metrics exported to {filepath}")
    
    def print_summary(self):
        """Print formatted metrics summary"""
        print("\n" + "="*70)
        print("GRAPH RAG METRICS SUMMARY")
        print("="*70)
        
        # Latency Stats
        print("\n📊 LATENCY METRICS:")
        print("-"*70)
        
        for operation in ['query', 'retrieval', 'generation']:
            stats = self.get_latency_stats(operation)
            if stats['count'] > 0:
                print(f"\n{operation.upper()} Latency:")
                print(f"  Count:     {stats['count']}")
                print(f"  Mean:      {stats['mean']:.2f} ms")
                print(f"  Median:    {stats['median']:.2f} ms")
                print(f"  P95:       {stats['p95']:.2f} ms")
                print(f"  P99:       {stats['p99']:.2f} ms")
                print(f"  Min:       {stats['min']:.2f} ms")
                print(f"  Max:       {stats['max']:.2f} ms")
        
        print("\n" + "="*70)


class LatencyTracker:
    """Context manager for tracking operation latency"""
    
    def __init__(self, metrics: RAGMetrics, operation: str):
        self.metrics = metrics
        self.operation = operation
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        end_time = time.time()
        latency_ms = (end_time - self.start_time) * 1000
        self.metrics.record_latency(latency_ms, self.operation)
        return False


def create_test_queries_with_ground_truth() -> List[Dict[str, Any]]:
    """
    Create test queries with ground truth for evaluation
    
    Returns list of queries with expected relevant documents
    """
    test_cases = [
        {
            'query': 'What is artificial intelligence?',
            'relevant_docs': ['ai_document.txt'],
            'expected_keywords': ['artificial intelligence', 'machine learning', 'neural networks'],
            'expected_entities': ['AI', 'Machine Learning', 'Deep Learning']
        },
        {
            'query': 'What companies are working on AI?',
            'relevant_docs': ['ai_document.txt'],
            'expected_keywords': ['google', 'openai', 'microsoft'],
            'expected_entities': ['Google', 'OpenAI', 'Microsoft']
        },
        {
            'query': 'Who are the godfathers of AI?',
            'relevant_docs': ['ai_document.txt'],
            'expected_keywords': ['hinton', 'lecun', 'bengio'],
            'expected_entities': ['Geoffrey Hinton', 'Yann LeCun', 'Yoshua Bengio']
        },
        {
            'query': 'What are the effects of climate change?',
            'relevant_docs': ['climate_document.txt'],
            'expected_keywords': ['temperature', 'sea level', 'extreme weather'],
            'expected_entities': ['Arctic', 'IPCC']
        },
        {
            'query': 'What solutions exist for climate change?',
            'relevant_docs': ['climate_document.txt'],
            'expected_keywords': ['renewable energy', 'solar', 'wind'],
            'expected_entities': ['Tesla', 'Paris Agreement']
        },
        {
            'query': 'Tell me about space exploration',
            'relevant_docs': ['space_document.txt'],
            'expected_keywords': ['nasa', 'spacex', 'mars'],
            'expected_entities': ['NASA', 'SpaceX', 'Elon Musk']
        },
        {
            'query': 'What is the International Space Station?',
            'relevant_docs': ['space_document.txt'],
            'expected_keywords': ['iss', 'astronauts', 'orbit'],
            'expected_entities': ['ISS', 'NASA']
        }
    ]
    
    return test_cases
