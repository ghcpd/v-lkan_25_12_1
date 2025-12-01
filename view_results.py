"""
Example script showing conflict analysis results
"""

import json

# Load and display sample results
print("=" * 70)
print("CONFLICT ANALYSIS - SAMPLE RESULTS")
print("=" * 70)

with open('output/conflicts_analysis.jsonl', 'r') as f:
    lines = f.readlines()
    
# Show a non-conflict sample
print("\n1. NON-CONFLICT SAMPLE (TICK-0001):")
print("-" * 70)
sample = json.loads(lines[0])
print(f"Text: {sample['text']}")
print(f"Is Conflict: {sample['is_conflict']}")
print(f"Suggested Label: {sample['suggested_label']}")
print(f"Confidence: {sample['confidence_score']:.4f}")
print(f"Reasoning: {sample['reasoning']}")

# Show a conflict sample
print("\n2. CONFLICT SAMPLE (TICK-0026):")
print("-" * 70)
sample = json.loads(lines[25])
print(f"Text: {sample['text']}")
print(f"Is Conflict: {sample['is_conflict']}")
print(f"Conflict Reason: {sample['conflict_reason']}")
print(f"Annotator Labels:")
for label in sample['labels']:
    print(f"  - {label['annotator']}: {label['intent']} ({label['urgency']})")
print(f"Suggested Label: {sample['suggested_label']}")
print(f"Confidence: {sample['confidence_score']:.4f}")
print(f"Reasoning: {sample['reasoning']}")

# Show summary report
print("\n3. ANALYSIS REPORT SUMMARY:")
print("-" * 70)
with open('output/analysis_report.json', 'r') as f:
    report = json.load(f)

print(f"Total Samples: {report['summary']['total_samples']}")
print(f"Conflict Samples: {report['summary']['conflict_samples']}")
print(f"Conflict Rate: {report['summary']['conflict_rate']*100:.1f}%")
print(f"Average Confidence: {report['summary']['average_confidence']:.4f}")

print("\nTop Conflict Reasons:")
for reason, count in list(report['conflict_analysis']['main_reasons'].items())[:3]:
    print(f"  - {reason}: {count}")

print("\nQuality Metrics:")
print(f"  - High confidence (≥0.8): {report['quality_metrics']['high_confidence_resolutions']}")
print(f"  - Medium confidence (0.5-0.8): {report['quality_metrics']['medium_confidence_resolutions']}")
print(f"  - Low confidence (<0.5): {report['quality_metrics']['low_confidence_resolutions']}")

print("\n" + "=" * 70)
