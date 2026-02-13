"""
Evaluation Script for Graph RAG System

Run this from: query-pipeline/evaluation/

Usage:
    python run_evaluation.py
    python run_evaluation.py --k 10
    python run_evaluation.py --output-dir results
"""

import sys
import os

# Add parent directories to path to import query pipeline modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)  # query-pipeline
grandparent_dir = os.path.dirname(parent_dir)  # graph-rag-demo

sys.path.append(parent_dir)  # Add query-pipeline to path
sys.path.append(grandparent_dir)  # Add graph-rag-demo to path

from config import Config
from query_pipeline import QueryPipeline
from evaluation_metrics import RAGMetrics, LatencyTracker, create_test_queries_with_ground_truth
import json
import time
from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class RAGEvaluator:
    """Comprehensive evaluator for Graph RAG system"""
    
    def __init__(self, query_pipeline: QueryPipeline):
        self.pipeline = query_pipeline
        self.metrics = RAGMetrics()
        self.test_results = []
    
    def evaluate_single_query(self, test_case: Dict[str, Any], 
                             k: int = 5) -> Dict[str, Any]:
        """
        Evaluate a single query and return detailed metrics
        
        Args:
            test_case: Dictionary with query, relevant_docs, expected_keywords, etc.
            k: Number of results to retrieve
            
        Returns:
            Dictionary with all metrics
        """
        query = test_case['query']
        relevant_docs = test_case['relevant_docs']
        expected_keywords = test_case.get('expected_keywords', [])
        
        logger.info(f"\n{'='*70}")
        logger.info(f"Evaluating Query: {query}")
        logger.info(f"{'='*70}")
        
        # Track total query latency
        with LatencyTracker(self.metrics, 'query'):
            # Track retrieval latency
            with LatencyTracker(self.metrics, 'retrieval'):
                result = self.pipeline.query(query, top_k=k, role='user')
        
        # Extract retrieved document sources
        retrieved_sources = result.get('sources', [])
        retrieved_doc_names = [os.path.basename(src) for src in retrieved_sources]
        
        # Calculate retrieval metrics
        retrieval_metrics = self.metrics.evaluate_retrieval(
            retrieved_docs=retrieved_doc_names,
            relevant_docs=relevant_docs,
            k_values=[1, 3, 5, 10]
        )
        
        # Calculate answer quality metrics
        answer = result.get('answer', '')
        answer_relevance = self.metrics.calculate_answer_relevance(answer, expected_keywords)
        answer_completeness = self.metrics.calculate_answer_completeness(answer)
        
        # Get retrieval stats
        retrieval_stats = result.get('retrieval_stats', {})
        
        # Compile results
        evaluation_result = {
            'query': query,
            'answer': answer,
            'retrieved_sources': retrieved_doc_names,
            'relevant_sources': relevant_docs,
            'retrieval_metrics': retrieval_metrics,
            'answer_quality': {
                'relevance': answer_relevance,
                'completeness': answer_completeness,
                'length': len(answer)
            },
            'retrieval_stats': retrieval_stats
        }
        
        # Print results
        self._print_evaluation_result(evaluation_result)
        
        return evaluation_result
    
    def _print_evaluation_result(self, result: Dict[str, Any]):
        """Print formatted evaluation results"""
        print(f"\n📝 QUERY: {result['query']}")
        print(f"\n📊 RETRIEVAL METRICS:")
        print(f"  Retrieved: {result['retrieval_metrics']['retrieved_count']} documents")
        print(f"  Relevant:  {result['retrieval_metrics']['relevant_count']} documents")
        print(f"\n  Recall@5:     {result['retrieval_metrics']['recall@5']:.3f}")
        print(f"  Precision@5:  {result['retrieval_metrics']['precision@5']:.3f}")
        print(f"  F1@5:         {result['retrieval_metrics']['f1@5']:.3f}")
        print(f"  NDCG@5:       {result['retrieval_metrics']['ndcg@5']:.3f}")
        print(f"  MRR:          {result['retrieval_metrics']['mrr']:.3f}")
        
        print(f"\n💬 ANSWER QUALITY:")
        print(f"  Relevance:    {result['answer_quality']['relevance']:.3f}")
        print(f"  Completeness: {result['answer_quality']['completeness']:.3f}")
        print(f"  Length:       {result['answer_quality']['length']} chars")
        
        print(f"\n🔍 RETRIEVAL STATS:")
        stats = result['retrieval_stats']
        print(f"  Vector results:      {stats.get('vector_results_count', 0)}")
        print(f"  Graph relationships: {stats.get('graph_results_count', 0)}")
        print(f"  Entities found:      {stats.get('entities_found', 0)}")
    
    def run_full_evaluation(self, test_cases: List[Dict[str, Any]] = None,
                           k: int = 5) -> Dict[str, Any]:
        """
        Run evaluation on all test cases
        
        Args:
            test_cases: List of test cases (if None, uses default)
            k: Number of results to retrieve
            
        Returns:
            Aggregate metrics across all test cases
        """
        if test_cases is None:
            test_cases = create_test_queries_with_ground_truth()
        
        logger.info(f"\n{'='*70}")
        logger.info(f"STARTING FULL EVALUATION - {len(test_cases)} Test Cases")
        logger.info(f"{'='*70}\n")
        
        all_results = []
        
        for i, test_case in enumerate(test_cases, 1):
            logger.info(f"\n--- Test Case {i}/{len(test_cases)} ---")
            
            try:
                result = self.evaluate_single_query(test_case, k=k)
                all_results.append(result)
                self.test_results.append(result)
            except Exception as e:
                logger.error(f"Error evaluating query '{test_case['query']}': {e}")
                continue
        
        # Calculate aggregate metrics
        aggregate = self._calculate_aggregate_metrics(all_results)
        
        # Print summary
        self._print_aggregate_summary(aggregate)
        
        return aggregate
    
    def _calculate_aggregate_metrics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate aggregate metrics across all test cases"""
        if not results:
            return {}
        
        # Aggregate retrieval metrics
        retrieval_metrics = {
            'recall@1': [],
            'recall@3': [],
            'recall@5': [],
            'precision@1': [],
            'precision@3': [],
            'precision@5': [],
            'f1@5': [],
            'ndcg@5': [],
            'mrr': []
        }
        
        answer_relevance = []
        answer_completeness = []
        
        for result in results:
            rm = result['retrieval_metrics']
            retrieval_metrics['recall@1'].append(rm.get('recall@1', 0))
            retrieval_metrics['recall@3'].append(rm.get('recall@3', 0))
            retrieval_metrics['recall@5'].append(rm.get('recall@5', 0))
            retrieval_metrics['precision@1'].append(rm.get('precision@1', 0))
            retrieval_metrics['precision@3'].append(rm.get('precision@3', 0))
            retrieval_metrics['precision@5'].append(rm.get('precision@5', 0))
            retrieval_metrics['f1@5'].append(rm.get('f1@5', 0))
            retrieval_metrics['ndcg@5'].append(rm.get('ndcg@5', 0))
            retrieval_metrics['mrr'].append(rm.get('mrr', 0))
            
            aq = result['answer_quality']
            answer_relevance.append(aq.get('relevance', 0))
            answer_completeness.append(aq.get('completeness', 0))
        
        # Calculate means
        import numpy as np
        
        aggregate = {
            'total_queries': len(results),
            'retrieval_metrics': {
                'mean_recall@1': np.mean(retrieval_metrics['recall@1']),
                'mean_recall@3': np.mean(retrieval_metrics['recall@3']),
                'mean_recall@5': np.mean(retrieval_metrics['recall@5']),
                'mean_precision@1': np.mean(retrieval_metrics['precision@1']),
                'mean_precision@3': np.mean(retrieval_metrics['precision@3']),
                'mean_precision@5': np.mean(retrieval_metrics['precision@5']),
                'mean_f1@5': np.mean(retrieval_metrics['f1@5']),
                'mean_ndcg@5': np.mean(retrieval_metrics['ndcg@5']),
                'mean_mrr': np.mean(retrieval_metrics['mrr'])
            },
            'answer_quality': {
                'mean_relevance': np.mean(answer_relevance),
                'mean_completeness': np.mean(answer_completeness)
            },
            'latency_metrics': self.metrics.get_full_report()
        }
        
        return aggregate
    
    def _print_aggregate_summary(self, aggregate: Dict[str, Any]):
        """Print formatted aggregate summary"""
        print("\n" + "="*70)
        print("AGGREGATE METRICS SUMMARY")
        print("="*70)
        
        print(f"\n📊 Total Queries Evaluated: {aggregate['total_queries']}")
        
        print(f"\n🎯 RETRIEVAL METRICS (Averages):")
        rm = aggregate['retrieval_metrics']
        print(f"  Recall@1:     {rm['mean_recall@1']:.3f}")
        print(f"  Recall@3:     {rm['mean_recall@3']:.3f}")
        print(f"  Recall@5:     {rm['mean_recall@5']:.3f}")
        print(f"  Precision@1:  {rm['mean_precision@1']:.3f}")
        print(f"  Precision@3:  {rm['mean_precision@3']:.3f}")
        print(f"  Precision@5:  {rm['mean_precision@5']:.3f}")
        print(f"  F1@5:         {rm['mean_f1@5']:.3f}")
        print(f"  NDCG@5:       {rm['mean_ndcg@5']:.3f}")
        print(f"  MRR:          {rm['mean_mrr']:.3f}")
        
        print(f"\n💬 ANSWER QUALITY (Averages):")
        aq = aggregate['answer_quality']
        print(f"  Relevance:    {aq['mean_relevance']:.3f}")
        print(f"  Completeness: {aq['mean_completeness']:.3f}")
        
        # Print latency metrics
        self.metrics.print_summary()
    
    def export_results(self, filepath: str = 'evaluation_results.json'):
        """Export detailed results to JSON file"""
        aggregate = self._calculate_aggregate_metrics(self.test_results)
        
        output = {
            'aggregate_metrics': aggregate,
            'individual_results': self.test_results,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2)
        
        logger.info(f"\n✅ Results exported to: {filepath}")
    
    def export_csv_report(self, filepath: str = 'evaluation_report.csv'):
        """Export metrics to CSV for easy analysis"""
        import csv
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                'Query', 'Recall@5', 'Precision@5', 'F1@5', 'NDCG@5', 'MRR',
                'Answer Relevance', 'Answer Completeness', 
                'Vector Results', 'Graph Results', 'Entities Found'
            ])
            
            # Write data
            for result in self.test_results:
                rm = result['retrieval_metrics']
                aq = result['answer_quality']
                stats = result['retrieval_stats']
                
                writer.writerow([
                    result['query'],
                    f"{rm.get('recall@5', 0):.3f}",
                    f"{rm.get('precision@5', 0):.3f}",
                    f"{rm.get('f1@5', 0):.3f}",
                    f"{rm.get('ndcg@5', 0):.3f}",
                    f"{rm.get('mrr', 0):.3f}",
                    f"{aq.get('relevance', 0):.3f}",
                    f"{aq.get('completeness', 0):.3f}",
                    stats.get('vector_results_count', 0),
                    stats.get('graph_results_count', 0),
                    stats.get('entities_found', 0)
                ])
        
        logger.info(f"✅ CSV report exported to: {filepath}")


def main():
    """Main evaluation script"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Evaluate Graph RAG System')
    parser.add_argument('--output-dir', type=str, default='./results',
                       help='Directory to save evaluation results')
    parser.add_argument('--k', type=int, default=5,
                       help='Number of results to retrieve (K)')
    parser.add_argument('--custom-queries', type=str,
                       help='Path to JSON file with custom test queries')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Initialize query pipeline
    logger.info("Initializing Query Pipeline...")
    pipeline = QueryPipeline()
    
    # Create evaluator
    evaluator = RAGEvaluator(pipeline)
    
    # Load test cases
    if args.custom_queries:
        with open(args.custom_queries, 'r') as f:
            test_cases = json.load(f)
    else:
        test_cases = create_test_queries_with_ground_truth()
    
    # Run evaluation
    logger.info(f"\nRunning evaluation with K={args.k}")
    aggregate = evaluator.run_full_evaluation(test_cases, k=args.k)
    
    # Export results
    json_path = os.path.join(args.output_dir, 'evaluation_results.json')
    csv_path = os.path.join(args.output_dir, 'evaluation_report.csv')
    
    evaluator.export_results(json_path)
    evaluator.export_csv_report(csv_path)
    
    # Close pipeline
    pipeline.close()
    
    logger.info(f"\n{'='*70}")
    logger.info("EVALUATION COMPLETE!")
    logger.info(f"{'='*70}")
    logger.info(f"\nResults saved to:")
    logger.info(f"  - JSON: {json_path}")
    logger.info(f"  - CSV:  {csv_path}")


if __name__ == "__main__":
    main()
