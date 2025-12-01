"""
Comprehensive Test Suite for Label Conflict Detection System

This module provides automated tests for:
1. Correct detection of conflicts
2. Accurate extraction of conflict samples
3. Reliability of suggested final labels
4. Correct reasoning and explanation for disagreements
5. Handling datasets with multiple documents or batches
"""

import unittest
import json
import os
import tempfile
from typing import List, Dict, Any
from conflict_analyzer import (
    ConflictAnalyzer, 
    ConflictAnalysis,
    AnnotatorLabel
)


class TestConflictDetection(unittest.TestCase):
    """Test cases for conflict detection functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
    
    def test_no_conflict_same_labels(self):
        """Test that samples with identical labels are not marked as conflicts"""
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
        ]
        
        is_conflict, conflict_type = self.analyzer.detect_conflict(annotations)
        
        self.assertFalse(is_conflict)
        self.assertEqual(conflict_type, "none")
    
    def test_conflict_different_intents(self):
        """Test detection of intent conflicts"""
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "bug_report", "urgency": "high"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
        ]
        
        is_conflict, conflict_type = self.analyzer.detect_conflict(annotations)
        
        self.assertTrue(is_conflict)
        self.assertEqual(conflict_type, "intent")
    
    def test_conflict_different_urgencies(self):
        """Test detection of urgency conflicts"""
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "billing_issue", "urgency": "medium"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
        ]
        
        is_conflict, conflict_type = self.analyzer.detect_conflict(annotations)
        
        self.assertTrue(is_conflict)
        self.assertEqual(conflict_type, "urgency")
    
    def test_conflict_both_intent_and_urgency(self):
        """Test detection of conflicts in both intent and urgency"""
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "bug_report", "urgency": "critical"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
        ]
        
        is_conflict, conflict_type = self.analyzer.detect_conflict(annotations)
        
        self.assertTrue(is_conflict)
        self.assertEqual(conflict_type, "both")
    
    def test_empty_annotations(self):
        """Test handling of empty annotations"""
        annotations = []
        
        is_conflict, conflict_type = self.analyzer.detect_conflict(annotations)
        
        self.assertFalse(is_conflict)
        self.assertEqual(conflict_type, "none")


class TestConflictExtraction(unittest.TestCase):
    """Test cases for conflict extraction functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary files"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_extract_conflicts_from_mixed_dataset(self):
        """Test extraction of only conflict samples from mixed dataset"""
        samples = [
            {
                "id": "test_001",
                "text": "Sample with agreement",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            },
            {
                "id": "test_002",
                "text": "Sample with conflict",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "bug_report", "urgency": "critical"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            },
            {
                "id": "test_003",
                "text": "Another sample with agreement",
                "annotations": [
                    {"annotator": "ann_01", "intent": "account_issue", "urgency": "medium"},
                    {"annotator": "ann_02", "intent": "account_issue", "urgency": "medium"},
                    {"annotator": "ann_03", "intent": "account_issue", "urgency": "medium"}
                ]
            }
        ]
        
        results = self.analyzer.process_dataset(samples)
        conflicts = [r for r in results if r.is_conflict]
        
        self.assertEqual(len(results), 3)
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].id, "test_002")
    
    def test_conflict_file_output(self):
        """Test that conflict-only file contains only conflicts"""
        samples = [
            {
                "id": "test_001",
                "text": "No conflict",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            },
            {
                "id": "test_002",
                "text": "Has conflict",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "bug_report", "urgency": "medium"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            }
        ]
        
        results = self.analyzer.process_dataset(samples)
        output_file = os.path.join(self.temp_dir, "conflicts.jsonl")
        self.analyzer.save_conflicts_only(results, output_file)
        
        # Read back and verify
        with open(output_file, 'r', encoding='utf-8') as f:
            saved_conflicts = [json.loads(line) for line in f]
        
        self.assertEqual(len(saved_conflicts), 1)
        self.assertEqual(saved_conflicts[0]["id"], "test_002")
        self.assertTrue(saved_conflicts[0]["is_conflict"])


class TestLabelSuggestion(unittest.TestCase):
    """Test cases for label suggestion functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
    
    def test_majority_vote_fallback(self):
        """Test that majority vote is used when no clear pattern exists"""
        text = "Generic text without clear indicators"
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_03", "intent": "bug_report", "urgency": "medium"}
        ]
        
        suggested_label, confidence, reasoning = self.analyzer.suggest_resolved_label(
            text, annotations, "both"
        )
        
        # Should suggest billing_issue based on majority (2 out of 3)
        self.assertTrue("billing_issue" in suggested_label)
        self.assertTrue(confidence > 0)
        self.assertTrue(len(reasoning) > 0)
    
    def test_keyword_based_suggestion(self):
        """Test that keyword analysis influences suggestion"""
        text = "The app crashes every time I try to open it"
        annotations = [
            {"annotator": "ann_01", "intent": "bug_report", "urgency": "critical"},
            {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_03", "intent": "bug_report", "urgency": "critical"}
        ]
        
        suggested_label, confidence, reasoning = self.analyzer.suggest_resolved_label(
            text, annotations, "both"
        )
        
        # Should suggest bug_report based on keywords
        self.assertTrue("bug_report" in suggested_label)
        self.assertTrue("critical" in suggested_label)
    
    def test_confidence_score_range(self):
        """Test that confidence scores are within valid range"""
        text = "Payment failed"
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "bug_report", "urgency": "medium"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
        ]
        
        suggested_label, confidence, reasoning = self.analyzer.suggest_resolved_label(
            text, annotations, "both"
        )
        
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_reasoning_quality(self):
        """Test that reasoning is provided and non-empty"""
        text = "I want a refund but the app says payment failed"
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "bug_report", "urgency": "medium"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
        ]
        
        suggested_label, confidence, reasoning = self.analyzer.suggest_resolved_label(
            text, annotations, "both"
        )
        
        self.assertIsNotNone(reasoning)
        self.assertGreater(len(reasoning), 20)  # Should be substantial
        # Should mention distribution
        self.assertTrue("distribution" in reasoning.lower() or "vote" in reasoning.lower())


class TestReasoningAnalysis(unittest.TestCase):
    """Test cases for conflict reasoning analysis"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
    
    def test_ambiguous_text_detection(self):
        """Test detection of ambiguous text patterns"""
        text = "I want a refund, but the payment hasn't been processed yet"
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_02", "intent": "general_inquiry", "urgency": "low"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "medium"}
        ]
        
        reason = self.analyzer.analyze_conflict_reason(text, annotations, "both")
        
        self.assertTrue("contradictory" in reason.lower() or "contrasting" in reason.lower())
    
    def test_multiple_aspects_detection(self):
        """Test detection of multiple aspects in text"""
        text = "The app crashes and I also need a refund for the subscription"
        annotations = [
            {"annotator": "ann_01", "intent": "bug_report", "urgency": "critical"},
            {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_03", "intent": "bug_report", "urgency": "critical"}
        ]
        
        reason = self.analyzer.analyze_conflict_reason(text, annotations, "intent")
        
        self.assertTrue("multiple" in reason.lower())
    
    def test_subjective_urgency_reasoning(self):
        """Test reasoning for subjective urgency assessments"""
        text = "Payment failed during checkout"
        annotations = [
            {"annotator": "ann_01", "intent": "billing_issue", "urgency": "critical"},
            {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "ann_03", "intent": "billing_issue", "urgency": "medium"}
        ]
        
        reason = self.analyzer.analyze_conflict_reason(text, annotations, "urgency")
        
        self.assertTrue("subjective" in reason.lower() or "urgency" in reason.lower())


class TestDatasetHandling(unittest.TestCase):
    """Test cases for dataset loading and batch processing"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary files"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_load_valid_jsonl(self):
        """Test loading valid JSONL file"""
        test_file = os.path.join(self.temp_dir, "test.jsonl")
        
        samples = [
            {"id": "test_001", "text": "Sample 1", "annotations": []},
            {"id": "test_002", "text": "Sample 2", "annotations": []}
        ]
        
        with open(test_file, 'w', encoding='utf-8') as f:
            for sample in samples:
                f.write(json.dumps(sample) + '\n')
        
        loaded = self.analyzer.load_dataset(test_file)
        
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["id"], "test_001")
    
    def test_load_empty_file(self):
        """Test loading empty file"""
        test_file = os.path.join(self.temp_dir, "empty.jsonl")
        
        with open(test_file, 'w', encoding='utf-8') as f:
            pass
        
        loaded = self.analyzer.load_dataset(test_file)
        
        self.assertEqual(len(loaded), 0)
    
    def test_process_large_batch(self):
        """Test processing large batch of samples"""
        samples = []
        for i in range(100):
            samples.append({
                "id": f"test_{i:03d}",
                "text": f"Sample text {i}",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            })
        
        results = self.analyzer.process_dataset(samples)
        
        self.assertEqual(len(results), 100)
        self.assertEqual(self.analyzer.total_samples, 100)
    
    def test_save_and_reload_results(self):
        """Test saving and reloading results maintains data integrity"""
        sample = {
            "id": "test_001",
            "text": "Test sample with conflict",
            "annotations": [
                {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                {"annotator": "ann_02", "intent": "bug_report", "urgency": "critical"},
                {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
            ]
        }
        
        results = self.analyzer.process_dataset([sample])
        output_file = os.path.join(self.temp_dir, "results.jsonl")
        self.analyzer.save_results(results, output_file)
        
        # Reload and verify
        with open(output_file, 'r', encoding='utf-8') as f:
            saved_results = [json.loads(line) for line in f]
        
        self.assertEqual(len(saved_results), 1)
        self.assertEqual(saved_results[0]["id"], "test_001")
        self.assertTrue(saved_results[0]["is_conflict"])
        self.assertIsNotNone(saved_results[0]["conflict_reason"])


class TestOutputFormat(unittest.TestCase):
    """Test cases for output format validation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
    
    def test_output_has_required_fields(self):
        """Test that output contains all required fields"""
        sample = {
            "id": "test_001",
            "text": "Test sample",
            "annotations": [
                {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                {"annotator": "ann_02", "intent": "bug_report", "urgency": "medium"},
                {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
            ]
        }
        
        analysis = self.analyzer.analyze_sample(sample)
        output = analysis.to_dict()
        
        required_fields = [
            "id", "text", "labels", "is_conflict", 
            "conflict_reason", "suggested_label"
        ]
        
        for field in required_fields:
            self.assertIn(field, output)
    
    def test_labels_format(self):
        """Test that labels are in correct format"""
        sample = {
            "id": "test_001",
            "text": "Test sample",
            "annotations": [
                {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
                {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
            ]
        }
        
        analysis = self.analyzer.analyze_sample(sample)
        output = analysis.to_dict()
        
        self.assertIsInstance(output["labels"], list)
        self.assertEqual(len(output["labels"]), 3)
        
        for label in output["labels"]:
            self.assertIn("annotator", label)
            self.assertIn("label", label)
            # Label should be in format "intent:urgency"
            self.assertIn(":", label["label"])
    
    def test_suggested_label_format(self):
        """Test that suggested label is in correct format"""
        sample = {
            "id": "test_001",
            "text": "Test sample",
            "annotations": [
                {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
                {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
            ]
        }
        
        analysis = self.analyzer.analyze_sample(sample)
        output = analysis.to_dict()
        
        # Should be in format "intent:urgency"
        self.assertIn(":", output["suggested_label"])
        parts = output["suggested_label"].split(":")
        self.assertEqual(len(parts), 2)


class TestSummaryGeneration(unittest.TestCase):
    """Test cases for summary generation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ConflictAnalyzer()
    
    def test_summary_statistics(self):
        """Test that summary contains correct statistics"""
        samples = [
            {
                "id": "test_001",
                "text": "No conflict",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            },
            {
                "id": "test_002",
                "text": "Has conflict",
                "annotations": [
                    {"annotator": "ann_01", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "ann_02", "intent": "bug_report", "urgency": "critical"},
                    {"annotator": "ann_03", "intent": "billing_issue", "urgency": "high"}
                ]
            }
        ]
        
        results = self.analyzer.process_dataset(samples)
        summary = self.analyzer.generate_summary(results)
        
        self.assertEqual(summary["total_samples"], 2)
        self.assertEqual(summary["conflict_samples"], 1)
        self.assertEqual(summary["agreement_samples"], 1)
        self.assertEqual(summary["conflict_rate"], 0.5)
        self.assertIn("average_confidence_all", summary)
        self.assertIn("average_confidence_conflicts", summary)


def run_test_suite():
    """Run the complete test suite and generate report"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestConflictDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestConflictExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestLabelSuggestion))
    suite.addTests(loader.loadTestsFromTestCase(TestReasoningAnalysis))
    suite.addTests(loader.loadTestsFromTestCase(TestDatasetHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestOutputFormat))
    suite.addTests(loader.loadTestsFromTestCase(TestSummaryGeneration))
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    result = run_test_suite()
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*60)
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)
