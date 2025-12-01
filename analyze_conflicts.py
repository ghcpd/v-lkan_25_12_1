"""
Main script for analyzing label conflicts in tickets dataset.

Usage:
    python analyze_conflicts.py --input tickets_label.jsonl --output conflicts_analysis.jsonl --report analysis_report.json
"""

import json
import argparse
from pathlib import Path
from typing import List, Dict, Any
from conflict_analyzer import (
    TicketSample, ConflictDetector, ConflictAnalysis
)


def load_jsonl(filepath: str) -> List[Dict[str, Any]]:
    """Load JSONL file and return list of dictionaries."""
    data = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data


def save_jsonl(data: List[Dict[str, Any]], filepath: str) -> None:
    """Save list of dictionaries to JSONL file."""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')


def generate_analysis_report(
    analyses: List[ConflictAnalysis]
) -> Dict[str, Any]:
    """Generate a comprehensive analysis report."""
    total_samples = len(analyses)
    conflict_samples = [a for a in analyses if a.is_conflict]
    non_conflict_samples = [a for a in analyses if not a.is_conflict]

    # Analyze conflict causes
    conflict_reasons = {}
    for analysis in conflict_samples:
        if analysis.conflict_reason:
            for reason in analysis.conflict_reason.split('; '):
                if reason not in conflict_reasons:
                    conflict_reasons[reason] = 0
                conflict_reasons[reason] += 1

    # Calculate average confidence
    avg_confidence = (
        sum(a.confidence_score for a in analyses) / len(analyses)
        if analyses else 0
    )

    # Conflict statistics
    conflict_rate = len(conflict_samples) / total_samples if total_samples > 0 else 0

    # Most common intents in conflicts
    conflict_intents = {}
    for analysis in conflict_samples:
        for label in analysis.labels:
            intent = label['intent']
            if intent not in conflict_intents:
                conflict_intents[intent] = 0
            conflict_intents[intent] += 1

    return {
        'summary': {
            'total_samples': total_samples,
            'conflict_samples': len(conflict_samples),
            'non_conflict_samples': len(non_conflict_samples),
            'conflict_rate': round(conflict_rate, 4),
            'average_confidence': round(avg_confidence, 4)
        },
        'conflict_analysis': {
            'main_reasons': conflict_reasons,
            'most_common_intents_in_conflicts': conflict_intents
        },
        'quality_metrics': {
            'high_confidence_resolutions': len([a for a in analyses if a.confidence_score >= 0.8]),
            'medium_confidence_resolutions': len([a for a in analyses if 0.5 <= a.confidence_score < 0.8]),
            'low_confidence_resolutions': len([a for a in analyses if a.confidence_score < 0.5])
        }
    }


def main():
    parser = argparse.ArgumentParser(
        description='Analyze label conflicts in multi-annotator dataset'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to input JSONL file'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to output JSONL file with conflict analysis'
    )
    parser.add_argument(
        '--report',
        required=True,
        help='Path to output JSON report file'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    # Load input data
    print(f"Loading data from {args.input}...")
    raw_data = load_jsonl(args.input)
    print(f"Loaded {len(raw_data)} samples")

    # Initialize detector
    detector = ConflictDetector()

    # Analyze each sample
    print("Analyzing conflicts...")
    analyses = []
    for i, sample_data in enumerate(raw_data):
        sample = TicketSample.from_dict(sample_data)
        analysis = detector.analyze(sample)
        analyses.append(analysis)

        if args.verbose and analysis.is_conflict:
            print(f"  [{i+1}] {sample.id}: CONFLICT - {analysis.conflict_reason}")

    # Save analysis results
    print(f"Saving analysis to {args.output}...")
    output_data = [a.to_dict() for a in analyses]
    save_jsonl(output_data, args.output)

    # Generate and save report
    print(f"Generating report...")
    report = generate_analysis_report(analyses)
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    with open(args.report, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

    # Print summary
    print("\n" + "="*60)
    print("CONFLICT ANALYSIS SUMMARY")
    print("="*60)
    print(f"Total samples: {report['summary']['total_samples']}")
    print(f"Conflict samples: {report['summary']['conflict_samples']}")
    print(f"Non-conflict samples: {report['summary']['non_conflict_samples']}")
    print(f"Conflict rate: {report['summary']['conflict_rate']*100:.2f}%")
    print(f"Average confidence: {report['summary']['average_confidence']:.4f}")
    print("\nConflict Reasons:")
    for reason, count in sorted(
        report['conflict_analysis']['main_reasons'].items(),
        key=lambda x: x[1],
        reverse=True
    ):
        print(f"  - {reason}: {count}")
    print("\nQuality Metrics:")
    print(f"  - High confidence (≥0.8): {report['quality_metrics']['high_confidence_resolutions']}")
    print(f"  - Medium confidence (0.5-0.8): {report['quality_metrics']['medium_confidence_resolutions']}")
    print(f"  - Low confidence (<0.5): {report['quality_metrics']['low_confidence_resolutions']}")
    print("="*60)
    print(f"\nOutput files created:")
    print(f"  - {args.output}")
    print(f"  - {args.report}")


if __name__ == '__main__':
    main()
