"""
Test Report Template and Generator

This module provides a framework for generating detailed test analysis reports
with easy-to-understand templates for test verification and results analysis.
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class TestResult:
    """Represents a single test result."""
    test_name: str
    status: str  # 'PASSED' or 'FAILED'
    message: str
    expected: Any
    actual: Any
    timestamp: str


class TestReportTemplate:
    """
    Template for detailed test analysis reports.

    Provides structured format for:
    - Unit test results
    - Integration test results
    - Conflict detection accuracy
    - Reasoning quality metrics
    - Label resolution reliability
    """

    def __init__(self, project_name: str = "Label Conflict Analyzer"):
        self.project_name = project_name
        self.timestamp = datetime.now().isoformat()
        self.test_results: List[TestResult] = []
        self.summary_metrics: Dict[str, Any] = {}

    def add_test_result(
        self,
        test_name: str,
        status: str,
        message: str,
        expected: Any,
        actual: Any
    ) -> None:
        """Add a test result to the report."""
        result = TestResult(
            test_name=test_name,
            status=status,
            message=message,
            expected=expected,
            actual=actual,
            timestamp=datetime.now().isoformat()
        )
        self.test_results.append(result)

    def set_summary_metrics(self, metrics: Dict[str, Any]) -> None:
        """Set summary metrics for the test run."""
        self.summary_metrics = metrics

    def generate_markdown_report(self) -> str:
        """Generate a human-readable Markdown report."""
        lines = []

        # Header
        lines.append(f"# {self.project_name} - Test Report")
        lines.append("")
        lines.append(f"**Generated:** {self.timestamp}")
        lines.append("")

        # Summary
        passed = sum(1 for r in self.test_results if r.status == 'PASSED')
        failed = sum(1 for r in self.test_results if r.status == 'FAILED')
        total = len(self.test_results)

        lines.append("## Executive Summary")
        lines.append("")
        lines.append(f"- **Total Tests:** {total}")
        lines.append(f"- **Passed:** {passed} ✓")
        lines.append(f"- **Failed:** {failed} ✗")
        if total > 0:
            pass_rate = (passed / total) * 100
            lines.append(f"- **Pass Rate:** {pass_rate:.2f}%")
        lines.append("")

        # Test Categories
        categories = self._categorize_tests()

        for category, tests in categories.items():
            lines.append(f"## {category}")
            lines.append("")
            for test in tests:
                status_icon = "✓" if test.status == "PASSED" else "✗"
                lines.append(f"### {status_icon} {test.test_name}")
                lines.append("")
                lines.append(f"**Status:** {test.status}")
                lines.append("")
                lines.append(f"**Message:** {test.message}")
                lines.append("")
                if test.expected is not None:
                    lines.append(f"**Expected:** `{test.expected}`")
                    lines.append("")
                if test.actual is not None:
                    lines.append(f"**Actual:** `{test.actual}`")
                    lines.append("")

        # Metrics
        if self.summary_metrics:
            lines.append("## Quality Metrics")
            lines.append("")
            for metric_name, metric_value in self.summary_metrics.items():
                lines.append(f"- **{metric_name}:** {metric_value}")
            lines.append("")

        # Recommendations
        lines.append("## Recommendations")
        lines.append("")
        if failed > 0:
            lines.append(f"- Fix {failed} failing test(s)")
            lines.append("- Review failed test details above")
        else:
            lines.append("- All tests passed! ✓")
            lines.append("- Consider adding more edge case tests")
        lines.append("")

        return "\n".join(lines)

    def generate_json_report(self) -> Dict[str, Any]:
        """Generate a structured JSON report."""
        passed = sum(1 for r in self.test_results if r.status == 'PASSED')
        failed = sum(1 for r in self.test_results if r.status == 'FAILED')
        total = len(self.test_results)

        return {
            'metadata': {
                'project_name': self.project_name,
                'timestamp': self.timestamp,
                'report_version': '1.0'
            },
            'summary': {
                'total_tests': total,
                'passed': passed,
                'failed': failed,
                'pass_rate': (passed / total * 100) if total > 0 else 0
            },
            'test_results': [
                {
                    'test_name': result.test_name,
                    'status': result.status,
                    'message': result.message,
                    'expected': result.expected,
                    'actual': result.actual,
                    'timestamp': result.timestamp
                }
                for result in self.test_results
            ],
            'metrics': self.summary_metrics
        }

    def _categorize_tests(self) -> Dict[str, List[TestResult]]:
        """Categorize tests by type."""
        categories = {
            'Unit Tests': [],
            'Integration Tests': [],
            'Accuracy Tests': [],
            'Other Tests': []
        }

        for test in self.test_results:
            if 'unit' in test.test_name.lower():
                categories['Unit Tests'].append(test)
            elif 'integration' in test.test_name.lower():
                categories['Integration Tests'].append(test)
            elif 'accuracy' in test.test_name.lower():
                categories['Accuracy Tests'].append(test)
            else:
                categories['Other Tests'].append(test)

        return {k: v for k, v in categories.items() if v}


def create_conflict_detection_test_template() -> str:
    """Generate test template for conflict detection."""
    template = """
# Conflict Detection Test Template

## Test 1: Identical Labels (No Conflict)
- **Input:** Three annotators all label the same ticket with identical intent and urgency
- **Expected Output:** is_conflict = False
- **Verification:** Ensure no false positives for unanimous agreement

## Test 2: Intent Disagreement
- **Input:** Annotators assign different intent labels (e.g., bug_report vs billing_issue)
- **Expected Output:** is_conflict = True, conflict_reason mentions "Intent disagreement"
- **Verification:** Verify conflict is detected and reason is accurate

## Test 3: Urgency Disagreement
- **Input:** Annotators assign different urgency levels (e.g., high vs low)
- **Expected Output:** is_conflict = True, conflict_reason mentions "Urgency disagreement"
- **Verification:** Verify conflict is detected even when intents agree

## Test 4: Both Intent and Urgency Conflicts
- **Input:** Annotators disagree on both intent and urgency
- **Expected Output:** is_conflict = True, conflict_reason mentions both aspects
- **Verification:** Ensure comprehensive conflict detection

## Test 5: 2-1 Split (Majority Pattern)
- **Input:** Two annotators agree, one disagrees
- **Expected Output:** is_conflict = True, suggested_label reflects majority
- **Verification:** Suggested label should use majority voting
"""
    return template


def create_reasoning_test_template() -> str:
    """Generate test template for reasoning quality."""
    template = """
# Reasoning Quality Test Template

## Test 1: Ambiguous Text Detection
- **Input:** Text with ambiguous language ("might", "maybe", "could")
- **Expected Output:** conflict_reason includes "ambiguous language"
- **Verification:** Ensure system identifies ambiguous wording

## Test 2: Multiple Aspects Detection
- **Input:** Text mentioning both bug and payment issues
- **Expected Output:** conflict_reason mentions "multiple aspects"
- **Verification:** Verify multi-aspect text is recognized

## Test 3: Contrasting Information
- **Input:** Text with contrasting statements ("but", "however")
- **Expected Output:** conflict_reason includes "contrasting information"
- **Verification:** Ensure conflicting content is detected

## Test 4: Clear Reasoning Explanation
- **Input:** Any conflicting sample
- **Expected Output:** reasoning field is non-empty and informative
- **Verification:** Reasoning should explain the suggested label choice
"""
    return template


def create_label_resolution_test_template() -> str:
    """Generate test template for label resolution."""
    template = """
# Label Resolution Test Template

## Test 1: Unanimous Agreement Resolution
- **Input:** All annotators assign identical labels
- **Expected Output:** 
  - suggested_label = unanimous label
  - confidence_score = 1.0
  - reasoning mentions agreement
- **Verification:** Perfect confidence for unanimous cases

## Test 2: Majority Vote Resolution
- **Input:** 2-1 or 2-2-1 split patterns
- **Expected Output:** 
  - suggested_label follows majority
  - confidence_score > 0.5 but < 1.0
  - reasoning explains voting
- **Verification:** Majority wins but confidence reflects disagreement

## Test 3: Confidence Scoring
- **Input:** Various conflict patterns (2-1, 3-way split)
- **Expected Output:** 
  - Higher confidence for closer agreement
  - confidence_score inversely correlates with disagreement
- **Verification:** Confidence accurately reflects agreement level

## Test 4: Escalation Heuristics
- **Input:** Text with urgency keywords + mixed annotator labels
- **Expected Output:** suggested_urgency may be escalated
- **Verification:** System appropriately handles urgency escalation
"""
    return template


if __name__ == '__main__':
    # Example usage
    report = TestReportTemplate("Label Conflict Analyzer")

    # Add sample test results
    report.add_test_result(
        test_name="Unit: Conflict Detection - Identical Labels",
        status="PASSED",
        message="Correctly identified no conflict for unanimous labels",
        expected=False,
        actual=False
    )
    report.add_test_result(
        test_name="Unit: Conflict Detection - Intent Disagreement",
        status="PASSED",
        message="Correctly detected intent disagreement conflict",
        expected=True,
        actual=True
    )
    report.add_test_result(
        test_name="Integration: Full Pipeline",
        status="PASSED",
        message="Successfully processed full dataset",
        expected="No errors",
        actual="Completed successfully"
    )

    # Set metrics
    report.set_summary_metrics({
        'Conflict Detection Accuracy': '100%',
        'Average Confidence Score': 0.87,
        'Reasoning Quality': 'High',
        'Processing Time': '2.3s'
    })

    # Generate reports
    print("=== MARKDOWN REPORT ===")
    print(report.generate_markdown_report())
    print("\n=== JSON REPORT ===")
    print(json.dumps(report.generate_json_report(), indent=2))

    print("\n=== TEST TEMPLATES ===")
    print(create_conflict_detection_test_template())
    print(create_reasoning_test_template())
    print(create_label_resolution_test_template())
