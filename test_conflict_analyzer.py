"""
Unit tests for conflict analyzer module.

Run with: python -m pytest test_conflict_analyzer.py -v
"""

import unittest
from conflict_analyzer import (
    Annotation, TicketSample, ConflictDetector, ConflictAnalysis
)


class TestAnnotation(unittest.TestCase):
    """Test Annotation class."""

    def test_annotation_creation(self):
        ann = Annotation(annotator='ann_01', intent='bug_report', urgency='high')
        self.assertEqual(ann.annotator, 'ann_01')
        self.assertEqual(ann.intent, 'bug_report')
        self.assertEqual(ann.urgency, 'high')

    def test_annotation_to_dict(self):
        ann = Annotation(annotator='ann_01', intent='bug_report', urgency='high')
        result = ann.to_dict()
        self.assertEqual(result['annotator'], 'ann_01')
        self.assertEqual(result['intent'], 'bug_report')
        self.assertEqual(result['urgency'], 'high')


class TestTicketSample(unittest.TestCase):
    """Test TicketSample class."""

    def test_ticket_creation_from_dict(self):
        data = {
            'id': 'TICK-001',
            'text': 'Test ticket',
            'annotations': [
                {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'high'},
                {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'high'}
            ]
        }
        sample = TicketSample.from_dict(data)
        self.assertEqual(sample.id, 'TICK-001')
        self.assertEqual(sample.text, 'Test ticket')
        self.assertEqual(len(sample.annotations), 2)


class TestConflictDetector(unittest.TestCase):
    """Test ConflictDetector class."""

    def setUp(self):
        self.detector = ConflictDetector()

    def test_no_conflict_identical_labels(self):
        annotations = [
            Annotation('ann_01', 'bug_report', 'high'),
            Annotation('ann_02', 'bug_report', 'high'),
            Annotation('ann_03', 'bug_report', 'high')
        ]
        is_conflict, reason = self.detector.detect_conflict(annotations)
        self.assertFalse(is_conflict)
        self.assertIsNone(reason)

    def test_intent_conflict_detection(self):
        annotations = [
            Annotation('ann_01', 'bug_report', 'high'),
            Annotation('ann_02', 'billing_issue', 'high'),
            Annotation('ann_03', 'bug_report', 'high')
        ]
        is_conflict, reason = self.detector.detect_conflict(annotations)
        self.assertTrue(is_conflict)
        self.assertIn('Intent disagreement', reason)

    def test_urgency_conflict_detection(self):
        annotations = [
            Annotation('ann_01', 'bug_report', 'high'),
            Annotation('ann_02', 'bug_report', 'low'),
            Annotation('ann_03', 'bug_report', 'high')
        ]
        is_conflict, reason = self.detector.detect_conflict(annotations)
        self.assertTrue(is_conflict)
        self.assertIn('Urgency disagreement', reason)

    def test_both_conflicts_detection(self):
        annotations = [
            Annotation('ann_01', 'bug_report', 'high'),
            Annotation('ann_02', 'billing_issue', 'low'),
            Annotation('ann_03', 'bug_report', 'high')
        ]
        is_conflict, reason = self.detector.detect_conflict(annotations)
        self.assertTrue(is_conflict)
        self.assertIn('Intent disagreement', reason)
        self.assertIn('Urgency disagreement', reason)

    def test_empty_annotations(self):
        is_conflict, reason = self.detector.detect_conflict([])
        self.assertFalse(is_conflict)
        self.assertIsNone(reason)

    def test_single_annotation(self):
        annotations = [Annotation('ann_01', 'bug_report', 'high')]
        is_conflict, reason = self.detector.detect_conflict(annotations)
        self.assertFalse(is_conflict)
        self.assertIsNone(reason)

    def test_conflict_cause_analysis(self):
        sample = TicketSample(
            id='TICK-001',
            text='App crashes but payment went through',
            annotations=[
                Annotation('ann_01', 'bug_report', 'high'),
                Annotation('ann_02', 'billing_issue', 'medium')
            ]
        )
        cause = self.detector.analyze_conflict_cause(sample)
        self.assertIsNotNone(cause)
        self.assertGreater(len(cause), 0)

    def test_suggested_label_no_conflict(self):
        sample = TicketSample(
            id='TICK-001',
            text='App crashes',
            annotations=[
                Annotation('ann_01', 'bug_report', 'high'),
                Annotation('ann_02', 'bug_report', 'high'),
                Annotation('ann_03', 'bug_report', 'high')
            ]
        )
        label, confidence, reasoning = self.detector.suggest_resolved_label(sample, False)
        self.assertEqual(label['intent'], 'bug_report')
        self.assertEqual(label['urgency'], 'high')
        self.assertEqual(confidence, 1.0)
        self.assertIn('agreed', reasoning)

    def test_suggested_label_with_conflict_majority(self):
        sample = TicketSample(
            id='TICK-001',
            text='App crashes',
            annotations=[
                Annotation('ann_01', 'bug_report', 'high'),
                Annotation('ann_02', 'bug_report', 'high'),
                Annotation('ann_03', 'billing_issue', 'medium')
            ]
        )
        label, confidence, reasoning = self.detector.suggest_resolved_label(sample, True)
        self.assertEqual(label['intent'], 'bug_report')  # Majority
        self.assertEqual(label['urgency'], 'high')  # Majority
        self.assertGreater(confidence, 0)
        self.assertLess(confidence, 1.0)

    def test_full_analysis_no_conflict(self):
        sample = TicketSample(
            id='TICK-001',
            text='How can I reset my password?',
            annotations=[
                Annotation('ann_01', 'account_issue', 'low'),
                Annotation('ann_02', 'account_issue', 'low'),
                Annotation('ann_03', 'account_issue', 'low')
            ]
        )
        analysis = self.detector.analyze(sample)
        self.assertEqual(analysis.id, 'TICK-001')
        self.assertFalse(analysis.is_conflict)
        self.assertIsNone(analysis.conflict_reason)
        self.assertEqual(analysis.suggested_label['intent'], 'account_issue')
        self.assertEqual(analysis.confidence_score, 1.0)

    def test_full_analysis_with_conflict(self):
        sample = TicketSample(
            id='TICK-026',
            text='I want a refund but the app says payment failed.',
            annotations=[
                Annotation('ann_01', 'billing_issue', 'high'),
                Annotation('ann_02', 'bug_report', 'medium'),
                Annotation('ann_03', 'billing_issue', 'high')
            ]
        )
        analysis = self.detector.analyze(sample)
        self.assertEqual(analysis.id, 'TICK-026')
        self.assertTrue(analysis.is_conflict)
        self.assertIsNotNone(analysis.conflict_reason)
        self.assertEqual(analysis.suggested_label['intent'], 'billing_issue')
        self.assertGreater(analysis.confidence_score, 0)
        self.assertLess(analysis.confidence_score, 1.0)
        self.assertIsNotNone(analysis.reasoning)

    def test_labels_extraction(self):
        sample = TicketSample(
            id='TICK-001',
            text='Test',
            annotations=[
                Annotation('ann_01', 'bug_report', 'high'),
                Annotation('ann_02', 'bug_report', 'high')
            ]
        )
        analysis = self.detector.analyze(sample)
        self.assertEqual(len(analysis.labels), 2)
        self.assertEqual(analysis.labels[0]['annotator'], 'ann_01')
        self.assertEqual(analysis.labels[0]['intent'], 'bug_report')
        self.assertEqual(analysis.labels[0]['urgency'], 'high')

    def test_analysis_to_dict(self):
        sample = TicketSample(
            id='TICK-001',
            text='Test',
            annotations=[Annotation('ann_01', 'bug_report', 'high')]
        )
        analysis = self.detector.analyze(sample)
        result = analysis.to_dict()
        self.assertIn('id', result)
        self.assertIn('text', result)
        self.assertIn('labels', result)
        self.assertIn('is_conflict', result)
        self.assertIn('conflict_reason', result)
        self.assertIn('suggested_label', result)
        self.assertIn('confidence_score', result)
        self.assertIn('reasoning', result)


class TestMultipleSampleAnalysis(unittest.TestCase):
    """Test analysis across multiple samples."""

    def setUp(self):
        self.detector = ConflictDetector()

    def test_mixed_conflict_samples(self):
        samples = [
            TicketSample(
                id='TICK-001',
                text='App crashes',
                annotations=[
                    Annotation('ann_01', 'bug_report', 'high'),
                    Annotation('ann_02', 'bug_report', 'high'),
                    Annotation('ann_03', 'bug_report', 'high')
                ]
            ),
            TicketSample(
                id='TICK-026',
                text='I want a refund but the app says payment failed.',
                annotations=[
                    Annotation('ann_01', 'billing_issue', 'high'),
                    Annotation('ann_02', 'bug_report', 'medium'),
                    Annotation('ann_03', 'billing_issue', 'high')
                ]
            ),
            TicketSample(
                id='TICK-003',
                text='How can I reset my password?',
                annotations=[
                    Annotation('ann_01', 'account_issue', 'low'),
                    Annotation('ann_02', 'account_issue', 'low'),
                    Annotation('ann_03', 'account_issue', 'low')
                ]
            )
        ]

        analyses = [self.detector.analyze(sample) for sample in samples]

        conflict_count = sum(1 for a in analyses if a.is_conflict)
        self.assertEqual(conflict_count, 1)
        self.assertTrue(analyses[1].is_conflict)
        self.assertFalse(analyses[0].is_conflict)
        self.assertFalse(analyses[2].is_conflict)

    def test_different_majority_patterns(self):
        """Test different voting patterns in conflicts."""
        # 2-1 split for intent
        sample_2_1 = TicketSample(
            id='TICK-TEST-1',
            text='Test',
            annotations=[
                Annotation('ann_01', 'bug_report', 'high'),
                Annotation('ann_02', 'bug_report', 'high'),
                Annotation('ann_03', 'billing_issue', 'high')
            ]
        )
        analysis = self.detector.analyze(sample_2_1)
        self.assertEqual(analysis.suggested_label['intent'], 'bug_report')
        self.assertGreaterEqual(analysis.confidence_score, 0.5)

        # 1-1-1 three-way split (equal distribution - no majority)
        sample_1_1_1 = TicketSample(
            id='TICK-TEST-2',
            text='Test',
            annotations=[
                Annotation('ann_01', 'bug_report', 'low'),
                Annotation('ann_02', 'billing_issue', 'medium'),
                Annotation('ann_03', 'account_issue', 'high')
            ]
        )
        analysis = self.detector.analyze(sample_1_1_1)
        self.assertTrue(analysis.is_conflict)
        # With 3-way split on all dimensions, confidence will be based on first majority picked
        self.assertGreater(analysis.confidence_score, 0)


if __name__ == '__main__':
    unittest.main()
