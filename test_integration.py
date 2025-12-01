"""
Integration tests for the conflict analysis system.

Run with: python -m pytest test_integration.py -v
"""

import unittest
import json
import tempfile
from pathlib import Path
from analyze_conflicts import load_jsonl, save_jsonl, generate_analysis_report
from conflict_analyzer import TicketSample, ConflictDetector


class TestIntegration(unittest.TestCase):
    """Integration tests for the full conflict analysis pipeline."""

    def setUp(self):
        self.detector = ConflictDetector()
        self.temp_dir = tempfile.mkdtemp()

    def test_load_and_save_jsonl(self):
        """Test loading and saving JSONL files."""
        # Create test data
        test_data = [
            {
                'id': 'TICK-001',
                'text': 'Test ticket 1',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'high'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'high'}
                ]
            },
            {
                'id': 'TICK-002',
                'text': 'Test ticket 2',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'medium'},
                    {'annotator': 'ann_02', 'intent': 'account_issue', 'urgency': 'low'}
                ]
            }
        ]

        # Save
        filepath = Path(self.temp_dir) / 'test.jsonl'
        save_jsonl(test_data, str(filepath))
        self.assertTrue(filepath.exists())

        # Load
        loaded = load_jsonl(str(filepath))
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]['id'], 'TICK-001')
        self.assertEqual(loaded[1]['id'], 'TICK-002')

    def test_full_pipeline_small_dataset(self):
        """Test the full analysis pipeline."""
        test_data = [
            {
                'id': 'TICK-001',
                'text': 'App crashes every time I try to log in.',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'critical'}
                ]
            },
            {
                'id': 'TICK-026',
                'text': 'I want a refund but the app says payment failed.',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'medium'},
                    {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
                ]
            },
            {
                'id': 'TICK-003',
                'text': 'How can I reset my password?',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'account_issue', 'urgency': 'low'},
                    {'annotator': 'ann_02', 'intent': 'account_issue', 'urgency': 'low'},
                    {'annotator': 'ann_03', 'intent': 'account_issue', 'urgency': 'low'}
                ]
            }
        ]

        # Analyze
        analyses = []
        for sample_data in test_data:
            sample = TicketSample.from_dict(sample_data)
            analysis = self.detector.analyze(sample)
            analyses.append(analysis)

        # Verify results
        self.assertEqual(len(analyses), 3)
        self.assertFalse(analyses[0].is_conflict)
        self.assertTrue(analyses[1].is_conflict)
        self.assertFalse(analyses[2].is_conflict)

        # Save results
        output_data = [a.to_dict() for a in analyses]
        output_filepath = Path(self.temp_dir) / 'analysis.jsonl'
        save_jsonl(output_data, str(output_filepath))
        self.assertTrue(output_filepath.exists())

        # Load and verify
        loaded = load_jsonl(str(output_filepath))
        self.assertEqual(len(loaded), 3)
        self.assertTrue(loaded[1]['is_conflict'])

    def test_report_generation(self):
        """Test report generation with various datasets."""
        test_data = [
            {
                'id': 'TICK-001',
                'text': 'App crashes',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'critical'}
                ]
            },
            {
                'id': 'TICK-026',
                'text': 'Refund but app says payment failed.',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'medium'},
                    {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
                ]
            }
        ]

        analyses = []
        for sample_data in test_data:
            sample = TicketSample.from_dict(sample_data)
            analysis = self.detector.analyze(sample)
            analyses.append(analysis)

        report = generate_analysis_report(analyses)

        # Verify report structure
        self.assertIn('summary', report)
        self.assertIn('conflict_analysis', report)
        self.assertIn('quality_metrics', report)

        # Verify summary data
        self.assertEqual(report['summary']['total_samples'], 2)
        self.assertEqual(report['summary']['conflict_samples'], 1)
        self.assertEqual(report['summary']['non_conflict_samples'], 1)
        self.assertEqual(report['summary']['conflict_rate'], 0.5)

        # Verify quality metrics
        self.assertGreater(report['quality_metrics']['high_confidence_resolutions'], 0)

    def test_conflict_detection_accuracy(self):
        """Test accuracy of conflict detection on predefined samples."""
        known_conflicts = [
            {
                'id': 'TICK-026',
                'text': 'I want a refund but the app says payment failed.',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'medium'},
                    {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
                ],
                'expected_conflict': True
            },
            {
                'id': 'TICK-027',
                'text': 'The app crashes and payment did not go through.',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_02', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'critical'}
                ],
                'expected_conflict': True
            },
            {
                'id': 'TICK-001',
                'text': 'App crashes every time I try to log in.',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'critical'}
                ],
                'expected_conflict': False
            }
        ]

        correct = 0
        for sample_data in known_conflicts:
            expected = sample_data.pop('expected_conflict')
            sample = TicketSample.from_dict(sample_data)
            analysis = self.detector.analyze(sample)
            if analysis.is_conflict == expected:
                correct += 1

        accuracy = correct / len(known_conflicts)
        self.assertEqual(accuracy, 1.0)

    def test_suggested_label_reliability(self):
        """Test that suggested labels are reasonable."""
        test_data = [
            {
                'id': 'TICK-001',
                'text': 'App crashes',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'critical'}
                ]
            }
        ]

        sample = TicketSample.from_dict(test_data[0])
        analysis = self.detector.analyze(sample)

        # Suggested label should exist
        self.assertIsNotNone(analysis.suggested_label)
        self.assertIn('intent', analysis.suggested_label)
        self.assertIn('urgency', analysis.suggested_label)

        # For unanimous agreement, suggested label should be the agreed label
        self.assertEqual(analysis.suggested_label['intent'], 'bug_report')
        self.assertEqual(analysis.suggested_label['urgency'], 'critical')


if __name__ == '__main__':
    unittest.main()
