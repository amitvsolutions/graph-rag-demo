# Evaluation Module for Graph RAG System

This folder contains comprehensive evaluation tools for measuring the quality and performance of your Graph RAG system.

## 📂 Folder Structure

```
query-pipeline/
└── evaluation/
    ├── __init__.py              # Package init
    ├── evaluation_metrics.py    # Core metrics module
    ├── run_evaluation.py        # Main evaluation script
    ├── README.md               # This file
    └── results/                # Created when you run evaluation
        ├── evaluation_results.json
        └── evaluation_report.csv
```

## 🚀 Quick Start

### Run Evaluation

```bash
# Navigate to this directory
cd query-pipeline/evaluation

# Run with default settings
python run_evaluation.py

# Run with custom K value
python run_evaluation.py --k 10

# Run with custom output directory
python run_evaluation.py --output-dir my_results

# Run with custom test queries
python run_evaluation.py --custom-queries custom_test.json
```

## 📊 Metrics Included

### Retrieval Quality Metrics
- **Recall@K**: Percentage of relevant docs retrieved
- **Precision@K**: Percentage of retrieved docs that are relevant
- **F1@K**: Harmonic mean of Precision and Recall
- **NDCG@K**: Normalized Discounted Cumulative Gain
- **MAP@K**: Mean Average Precision
- **MRR**: Mean Reciprocal Rank

### Latency Metrics
- **Mean**: Average latency
- **Median (P50)**: 50th percentile
- **P95**: 95th percentile (SLA target)
- **P99**: 99th percentile
- **Min/Max**: Range
- **Std Dev**: Variability

### Answer Quality Metrics
- **Relevance**: Based on keyword matching
- **Completeness**: Answer length and structure
- **Context Precision**: How much context was used

## 📈 Output Files

### evaluation_results.json
Detailed JSON file with:
- Aggregate metrics
- Individual query results
- Full latency statistics
- Timestamp

### evaluation_report.csv
CSV file ready for Excel/Sheets with columns:
- Query
- Recall@5, Precision@5, F1@5
- NDCG@5, MRR
- Answer Relevance, Completeness
- Vector Results, Graph Results, Entities Found

## 🎯 Example Usage

### Basic Evaluation
```python
from evaluation_metrics import RAGMetrics, create_test_queries_with_ground_truth
from query_pipeline import QueryPipeline

# Initialize
pipeline = QueryPipeline()
metrics = RAGMetrics()

# Run queries
test_cases = create_test_queries_with_ground_truth()
for test in test_cases:
    result = pipeline.query(test['query'], top_k=5)
    # ... calculate metrics ...

# Print summary
metrics.print_summary()
```

### Custom Test Cases
Create `custom_queries.json`:
```json
[
  {
    "query": "Your question?",
    "relevant_docs": ["expected_doc.txt"],
    "expected_keywords": ["keyword1", "keyword2"],
    "expected_entities": ["Entity1", "Entity2"]
  }
]
```

Run:
```bash
python run_evaluation.py --custom-queries custom_queries.json
```

## 📊 Understanding the Metrics

### Good Baseline Values

| Metric | Good | Acceptable | Poor |
|--------|------|-----------|------|
| Recall@5 | >0.8 | 0.6-0.8 | <0.6 |
| Precision@5 | >0.6 | 0.4-0.6 | <0.4 |
| F1@5 | >0.7 | 0.5-0.7 | <0.5 |
| NDCG@5 | >0.8 | 0.6-0.8 | <0.6 |
| P95 Latency | <5s | 5-10s | >10s |

## 🔧 Integration with Pipeline

### Option 1: Standalone Evaluation
Just run `run_evaluation.py` periodically

### Option 2: Continuous Monitoring
Import metrics into your pipeline:

```python
from evaluation.evaluation_metrics import RAGMetrics

class QueryPipeline:
    def __init__(self):
        self.metrics = RAGMetrics()
    
    def query(self, query):
        # ... your code ...
        self.metrics.record_latency(latency, 'query')
```

## 📝 Notes

- First query is always slower (model loading)
- Latency includes network calls to OpenAI (if enabled)
- Ground truth is based on sample documents
- Customize test cases for your domain

## 🆘 Troubleshooting

### Import Errors
Make sure you run from the evaluation folder or add parent to path:
```python
import sys
sys.path.append('..')
```

### No Results
Verify data is ingested:
```bash
cd ../../data-ingestion-pipeline
python ingestion_pipeline.py --directory ../sample_data --role user
```

### Slow Performance
- Normal for first query (model loading)
- Check if OpenAI API is responding
- Monitor with: `docker stats`

## 📞 Support

Check the main documentation:
- `METRICS_INTEGRATION_GUIDE.md` - Complete guide
- `QUICK_METRICS_START.md` - 5-minute quickstart

---

**Happy Evaluating! 📊**


##### Complete Command Sequence #####
# 1. Start Docker
cd C:\amitv30\allGITprojects\ragdemo\graph-rag-demo
docker-compose up -d
timeout /t 30

# 2. Ingest Data
cd data-ingestion-pipeline
python ingestion_pipeline.py --directory ..\sample_data --role user

# 3. Test Query (Optional)
cd ..\query-pipeline
python query_pipeline.py --query "What is AI?" --role user

# 4. Run Evaluation
cd evaluation
python run_evaluation.py

# 5. View Results
start results\evaluation_report.csv
