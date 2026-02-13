# 📁 Setting Up Evaluation in Separate Folder

## Perfect! Here's how to set it up:

### ✅ Folder Structure

```
C:\amitv30\allGITprojects\ragdemo\graph-rag-demo\
├── config.py
├── docker-compose.yml
│
├── data-ingestion-pipeline/
│   ├── ingestion_pipeline.py
│   └── ... (other files)
│
├── query-pipeline/
│   ├── query_pipeline.py
│   ├── retriever.py
│   ├── context_builder.py
│   ├── llm_manager.py
│   ├── requirements.txt
│   │
│   └── evaluation/                    ⭐ NEW FOLDER
│       ├── __init__.py                ⭐ Add this
│       ├── evaluation_metrics.py      ⭐ Add this
│       ├── run_evaluation.py          ⭐ Add this
│       ├── README.md                  ⭐ Add this
│       └── results/                   📁 Created automatically
│           ├── evaluation_results.json
│           └── evaluation_report.csv
```

---

## 🚀 Step-by-Step Setup

### Step 1: Create Evaluation Folder

In VS Code terminal:

```powershell
cd C:\amitv30\allGITprojects\ragdemo\graph-rag-demo\query-pipeline
mkdir evaluation
cd evaluation
```

### Step 2: Download and Place Files

Download these 4 files and place them in the `evaluation` folder:

1. ✅ `__init__.py`
2. ✅ `evaluation_metrics.py`
3. ✅ `run_evaluation.py`
4. ✅ `README.md`

**After placing files, your evaluation folder should have:**
```
evaluation/
├── __init__.py
├── evaluation_metrics.py
├── run_evaluation.py
└── README.md
```

### Step 3: Run Evaluation

```powershell
# Make sure you're in the evaluation folder
cd C:\amitv30\allGITprojects\ragdemo\graph-rag-demo\query-pipeline\evaluation

# Activate virtual environment (if using one)
..\..\venv\Scripts\activate

# Run evaluation
python run_evaluation.py
```

**That's it!** No changes to your existing code needed! 🎉

---

## 🔍 What Changed from Original?

### Key Differences:

1. **Path Management**: The files automatically handle imports from parent directories
2. **Output Location**: Results go to `evaluation/results/` instead of root
3. **Independence**: Evaluation code is separate from your main pipeline

### Technical Details:

**In `run_evaluation.py`, these lines handle the path:**
```python
# Add parent directories to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)  # query-pipeline
grandparent_dir = os.path.dirname(parent_dir)  # graph-rag-demo

sys.path.append(parent_dir)  # For query_pipeline imports
sys.path.append(grandparent_dir)  # For config imports
```

This allows imports like:
```python
from config import Config  # From graph-rag-demo/
from query_pipeline import QueryPipeline  # From query-pipeline/
```

---

## ✅ Verify Installation

### Check Files Exist:
```powershell
cd C:\amitv30\allGITprojects\ragdemo\graph-rag-demo\query-pipeline\evaluation
dir
```

You should see:
```
__init__.py
evaluation_metrics.py
run_evaluation.py
README.md
```

### Test Import:
```powershell
python -c "from evaluation_metrics import RAGMetrics; print('✓ Import successful')"
```

Should print: `✓ Import successful`

---

## 🎯 Running Evaluation

### Basic Run:
```powershell
cd evaluation
python run_evaluation.py
```

### With Options:
```powershell
# Different K value
python run_evaluation.py --k 10

# Custom output location
python run_evaluation.py --output-dir my_results

# Custom test queries
python run_evaluation.py --custom-queries ../test_queries.json
```

---

## 📊 View Results

### Results are saved in:
```
evaluation/results/
├── evaluation_results.json  # Detailed metrics
└── evaluation_report.csv    # Excel-friendly
```

### Open in Excel:
```powershell
start results\evaluation_report.csv
```

### View JSON:
```powershell
type results\evaluation_results.json
```

---

## 🔧 Optional: Use from Other Scripts

### Import in Your Code:

```python
# From query-pipeline directory
from evaluation.evaluation_metrics import RAGMetrics

# Or from evaluation directory
import sys
sys.path.append('..')
from evaluation.evaluation_metrics import RAGMetrics
```

### Example Integration:

```python
# In your query_pipeline.py (optional)
from evaluation.evaluation_metrics import RAGMetrics

class QueryPipeline:
    def __init__(self):
        # ... existing code ...
        self.metrics = RAGMetrics()  # Add this
    
    def query(self, query, top_k=5, role="user"):
        import time
        start = time.time()
        
        # ... existing query code ...
        
        # Track latency
        latency_ms = (time.time() - start) * 1000
        self.metrics.record_latency(latency_ms, 'query')
        
        return result
```

---

## 📈 Expected Output

When you run `python run_evaluation.py`, you'll see:

```
============================================================
STARTING FULL EVALUATION - 7 Test Cases
============================================================

--- Test Case 1/7 ---
============================================================
Evaluating Query: What is artificial intelligence?
============================================================

📝 QUERY: What is artificial intelligence?

📊 RETRIEVAL METRICS:
  Retrieved: 1 documents
  Relevant:  1 documents

  Recall@5:     1.000
  Precision@5:  0.200
  F1@5:         0.333
  NDCG@5:       1.000
  MRR:          1.000

💬 ANSWER QUALITY:
  Relevance:    0.867
  Completeness: 1.000
  Length:       247 chars

[... more test cases ...]

============================================================
AGGREGATE METRICS SUMMARY
============================================================

📊 Total Queries Evaluated: 7

🎯 RETRIEVAL METRICS (Averages):
  Recall@5:     0.857
  Precision@5:  0.171
  F1@5:         0.283
  NDCG@5:       0.857
  MRR:          0.857

💬 ANSWER QUALITY (Averages):
  Relevance:    0.762
  Completeness: 0.943

📊 LATENCY METRICS:
QUERY Latency:
  Count:     7
  Mean:      8234.52 ms
  Median:    7891.33 ms
  P95:       12456.78 ms  ← What client wanted!
  P99:       13221.45 ms

✅ Results exported to: results/evaluation_results.json
✅ CSV report exported to: results/evaluation_report.csv
```

---

## 🎉 Benefits of Separate Folder

✅ **Clean Separation**: Evaluation code separate from main pipeline
✅ **No Conflicts**: Won't interfere with existing code
✅ **Easy Updates**: Update evaluation without touching pipeline
✅ **Better Organization**: Clear project structure
✅ **Reusable**: Can be used across different projects

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'config'"

**Solution:** Make sure you're running from the `evaluation` folder:
```powershell
cd C:\amitv30\allGITprojects\ragdemo\graph-rag-demo\query-pipeline\evaluation
python run_evaluation.py
```

### "ModuleNotFoundError: No module named 'query_pipeline'"

**Solution:** Check that `query_pipeline.py` exists in parent directory:
```powershell
cd ..
dir query_pipeline.py
cd evaluation
```

### Results folder not created

**Solution:** The script creates it automatically. If it fails, create manually:
```powershell
mkdir results
```

### Import errors with evaluation_metrics

**Solution:** Make sure `__init__.py` exists in evaluation folder:
```powershell
type __init__.py
```

---

## 📋 Quick Command Reference

```powershell
# Navigate to evaluation
cd C:\amitv30\allGITprojects\ragdemo\graph-rag-demo\query-pipeline\evaluation

# Run evaluation
python run_evaluation.py

# View results
type results\evaluation_results.json
start results\evaluation_report.csv

# Run with options
python run_evaluation.py --k 10 --output-dir my_results

# Check imports work
python -c "from evaluation_metrics import RAGMetrics; print('OK')"
```

---

## ✅ Final Checklist

Before running:
- [x] Created `evaluation` folder in `query-pipeline`
- [x] Placed all 4 files in the folder
- [x] Virtual environment activated (if using)
- [x] Data is ingested (ran ingestion pipeline)
- [x] Docker containers running (Qdrant & Neo4j)

Ready to run:
- [x] In correct directory: `query-pipeline/evaluation`
- [x] Run: `python run_evaluation.py`
- [x] Wait for evaluation to complete
- [x] Check `results/` folder for output

---

**Your evaluation is now in a clean, separate folder! 🎊**

No changes to your existing pipeline code needed!
