# Label Conflict Detection and Resolution System

A comprehensive system for identifying, analyzing, and resolving label conflicts in multi-annotator datasets. This tool helps improve annotation quality by detecting disagreements, explaining their causes, and suggesting resolved labels with confidence reasoning.

## 🎯 Features

- **Conflict Detection**: Automatically identifies samples where annotators disagree on labels
- **Intelligent Analysis**: Analyzes the root causes of disagreements (ambiguous text, multiple aspects, subjective interpretation, etc.)
- **Smart Label Resolution**: Suggests final labels using keyword analysis and contextual reasoning, not just majority voting
- **Comprehensive Testing**: Full test suite with automated report generation
- **Multiple Output Formats**: JSONL for data processing, JSON for summaries, HTML for visual reports
- **Docker Support**: Fully containerized for reproducible environments
- **Zero Dependencies**: Uses only Python standard library for maximum portability

## 📋 Requirements

- Python 3.7 or higher
- No external dependencies required (uses only Python standard library)
- Docker (optional, for containerized deployment)

## 🚀 Quick Start

### Option 1: Direct Python Execution

#### Windows
```cmd
# Run setup
setup.bat

# Run analysis
python conflict_analyzer.py tickets_label.jsonl --output output/results.jsonl
```

#### Linux/Mac
```bash
# Make setup script executable and run
chmod +x setup.sh
./setup.sh

# Run analysis
python3 conflict_analyzer.py tickets_label.jsonl --output output/results.jsonl
```

### Option 2: Docker

```bash
# Build the Docker image
docker build -t conflict-analyzer .

# Run analysis (Windows - PowerShell)
docker run -v ${PWD}:/app/data conflict-analyzer python conflict_analyzer.py /app/data/tickets_label.jsonl --output /app/data/output/results.jsonl

# Run analysis (Linux/Mac)
docker run -v $(pwd):/app/data conflict-analyzer python conflict_analyzer.py /app/data/tickets_label.jsonl --output /app/data/output/results.jsonl

# Run tests
docker run conflict-analyzer python test_conflict_analyzer.py
```

## 📖 Usage

### Basic Usage

```bash
python conflict_analyzer.py <input_file> [options]
```

### Command Line Options

```
positional arguments:
  input_file            Path to input JSONL file

optional arguments:
  --output OUTPUT       Path to output JSONL file (default: analyzed_results.jsonl)
  --conflicts-only FILE Path to conflicts-only output file (default: conflicts_only.jsonl)
  --summary FILE        Path to summary JSON file (default: analysis_summary.json)
```

### Example

```bash
python conflict_analyzer.py tickets_label.jsonl \
    --output output/analyzed_results.jsonl \
    --conflicts-only output/conflicts_only.jsonl \
    --summary output/analysis_summary.json
```

## 📥 Input Format

The input file should be in JSONL (JSON Lines) format, with each line containing:

```json
{
  "id": "TICK-0001",
  "text": "The text to be analyzed",
  "annotations": [
    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
    {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
  ]
}
```

## 📤 Output Format

### Main Output (analyzed_results.jsonl)

Each line contains:

```json
{
  "id": "TICK-0026",
  "text": "I want a refund but the app says payment failed.",
  "labels": [
    {"annotator": "ann_01", "label": "billing_issue:high"},
    {"annotator": "ann_02", "label": "bug_report:medium"},
    {"annotator": "ann_03", "label": "billing_issue:high"}
  ],
  "is_conflict": true,
  "conflict_reason": "The text contains contradictory or contrasting elements (e.g., 'but', 'however') that may lead to different interpretations. The text contains keywords matching multiple intents: billing_issue, bug_report. This creates ambiguity in determining the primary issue.",
  "suggested_label": "billing_issue:high",
  "confidence_score": 0.75,
  "reasoning": "Text analysis shows strongest match with 'billing_issue' based on keyword presence. Text analysis indicates 'high' urgency based on keyword indicators. Intent distribution: [billing_issue: 2, bug_report: 1]. Urgency distribution: [high: 2, medium: 1]."
}
```

### Conflicts Only (conflicts_only.jsonl)

Contains only samples where `is_conflict: true`, in the same format as above.

### Summary (analysis_summary.json)

```json
{
  "total_samples": 50,
  "conflict_samples": 5,
  "agreement_samples": 45,
  "conflict_rate": 0.1,
  "average_confidence_all": 0.95,
  "average_confidence_conflicts": 0.72,
  "conflict_reasons_distribution": {
    "The text contains contradictory or contrasting elements": 3,
    "The text mentions multiple aspects or issues": 2
  }
}
```

## 🧪 Testing

### Run All Tests

```bash
# Basic test run
python test_conflict_analyzer.py

# Generate detailed HTML and JSON test reports
python generate_test_report.py
```

### Test Coverage

The test suite includes:

1. **Conflict Detection Tests**
   - No conflict with identical labels
   - Intent conflicts
   - Urgency conflicts
   - Combined intent and urgency conflicts
   - Edge cases (empty annotations)

2. **Conflict Extraction Tests**
   - Extracting conflicts from mixed datasets
   - File output verification
   - Data integrity checks

3. **Label Suggestion Tests**
   - Majority vote fallback
   - Keyword-based suggestions
   - Confidence score validation
   - Reasoning quality checks

4. **Reasoning Analysis Tests**
   - Ambiguous text detection
   - Multiple aspects detection
   - Subjective interpretation handling

5. **Dataset Handling Tests**
   - JSONL loading
   - Batch processing
   - Large dataset handling
   - Save and reload integrity

6. **Output Format Tests**
   - Required field validation
   - Label format verification
   - Suggested label format

7. **Summary Generation Tests**
   - Statistics accuracy
   - Distribution calculations

### Test Reports

After running `python generate_test_report.py`, you'll find:

- **HTML Report**: `reports/test_report_<timestamp>.html` - Visual, detailed report
- **JSON Report**: `reports/test_report_<timestamp>.json` - Machine-readable results

## 🏗️ Architecture

### Core Components

1. **ConflictAnalyzer**: Main class for conflict detection and analysis
   - `load_dataset()`: Load JSONL input files
   - `detect_conflict()`: Identify label disagreements
   - `analyze_conflict_reason()`: Explain why conflicts occur
   - `suggest_resolved_label()`: Propose final labels with reasoning
   - `process_dataset()`: Batch process all samples
   - `save_results()`: Write outputs in various formats

2. **ConflictAnalysis**: Data class representing analysis results
   - Stores all analysis information for a single sample
   - Provides JSON serialization

3. **AnnotatorLabel**: Data class for individual annotations
   - Handles label formatting and comparison

### Analysis Logic

#### Conflict Detection
- Compares all annotations for each sample
- Detects disagreements in intent, urgency, or both
- Returns conflict type for targeted analysis

#### Reason Analysis
- **Ambiguous Text**: Detects contradictory conjunctions (but, however, etc.)
- **Multiple Aspects**: Identifies compound issues (and, also, etc.)
- **Intent Conflicts**: Analyzes when text matches multiple intent patterns
- **Urgency Conflicts**: Examines subjective urgency assessments

#### Label Resolution
1. **Keyword Analysis**: Matches text against intent/urgency patterns
2. **Scoring**: Calculates confidence based on keyword presence
3. **Contextual Reasoning**: Explains the suggestion with distribution data
4. **Fallback**: Uses majority vote when no clear pattern exists

## 📊 Example Workflow

```python
from conflict_analyzer import ConflictAnalyzer

# Initialize analyzer
analyzer = ConflictAnalyzer()

# Load dataset
samples = analyzer.load_dataset('tickets_label.jsonl')

# Process all samples
results = analyzer.process_dataset(samples)

# Save results
analyzer.save_results(results, 'output/analyzed_results.jsonl')
analyzer.save_conflicts_only(results, 'output/conflicts_only.jsonl')

# Generate summary
summary = analyzer.generate_summary(results)
```

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t conflict-analyzer .
```

### Run Analysis

```bash
# Windows (PowerShell)
docker run -v ${PWD}:/app/data -v ${PWD}/output:/app/output `
  conflict-analyzer python conflict_analyzer.py `
  /app/data/tickets_label.jsonl `
  --output /app/output/results.jsonl

# Linux/Mac
docker run -v $(pwd):/app/data -v $(pwd)/output:/app/output \
  conflict-analyzer python conflict_analyzer.py \
  /app/data/tickets_label.jsonl \
  --output /app/output/results.jsonl
```

### Run Tests in Docker

```bash
docker run conflict-analyzer python test_conflict_analyzer.py
```

## 📁 Project Structure

```
.
├── conflict_analyzer.py          # Main analysis module
├── test_conflict_analyzer.py     # Comprehensive test suite
├── generate_test_report.py       # Test report generator
├── requirements.txt               # Python dependencies (none required)
├── Dockerfile                     # Docker configuration
├── setup.sh                       # Setup script (Linux/Mac)
├── setup.bat                      # Setup script (Windows)
├── tickets_label.jsonl           # Sample input data
├── README.md                      # This file
├── output/                        # Output directory (created by setup)
│   ├── analyzed_results.jsonl    # All analysis results
│   ├── conflicts_only.jsonl      # Conflict samples only
│   └── analysis_summary.json     # Summary statistics
└── reports/                       # Test reports (created by setup)
    ├── test_report_*.html         # HTML test reports
    └── test_report_*.json         # JSON test reports
```

## 🔍 Conflict Detection Examples

### Example 1: Intent Conflict

**Text**: "I want a refund but the app says payment failed."

**Annotations**:
- ann_01: `billing_issue:high`
- ann_02: `bug_report:medium`
- ann_03: `billing_issue:high`

**Analysis**:
- **Conflict Type**: Both (intent and urgency)
- **Reason**: Text contains contradictory elements and keywords for multiple intents
- **Suggested Label**: `billing_issue:high`
- **Reasoning**: Text analysis shows strongest match with 'billing_issue' based on keyword presence

### Example 2: Urgency Conflict

**Text**: "Payment failed during checkout"

**Annotations**:
- ann_01: `billing_issue:critical`
- ann_02: `billing_issue:high`
- ann_03: `billing_issue:medium`

**Analysis**:
- **Conflict Type**: Urgency only
- **Reason**: Subjective interpretation of urgency levels
- **Suggested Label**: `billing_issue:high`
- **Reasoning**: Based on urgency indicators and majority assessment

## 🎓 Best Practices

### For Annotation Quality
1. Review conflict samples to identify annotation guideline gaps
2. Use conflict reasons to improve annotator training
3. Analyze high-conflict-rate categories for guideline clarification

### For System Integration
1. Use the JSON summary for monitoring annotation quality over time
2. Integrate conflict detection into annotation workflow for real-time feedback
3. Use suggested labels as starting points for adjudication

### For Performance
1. Process large datasets in batches if memory is limited
2. Use Docker for consistent environments across teams
3. Generate test reports regularly to ensure system integrity

## 🤝 Contributing

Contributions are welcome! Areas for enhancement:

- Additional conflict reason patterns
- Support for more annotation types (multi-label, regression, etc.)
- Integration with popular annotation platforms
- Advanced ML-based label suggestion
- Interactive conflict resolution UI

## 📝 License

This project is provided as-is for educational and research purposes.

## 📧 Support

For issues, questions, or suggestions, please create an issue in the repository or contact the development team.

## 🙏 Acknowledgments

This system was built to address real-world challenges in multi-annotator labeling workflows, with a focus on transparency, reproducibility, and actionable insights.

---

**Version**: 1.0.0  
**Last Updated**: December 2025  
**Python Version**: 3.7+
