"""
Test Report Generator for Label Conflict Detection System

This module generates comprehensive HTML and JSON test reports
for easy analysis of test results and system performance.
"""

import json
import os
import datetime
from typing import Dict, List, Any
import unittest


class TestReportGenerator:
    """Generate detailed test reports in multiple formats"""
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_html_report(self, test_result: unittest.TestResult, 
                            execution_time: float) -> str:
        """
        Generate HTML test report
        
        Args:
            test_result: Test result object
            execution_time: Total execution time in seconds
            
        Returns:
            Path to generated HTML report
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(self.output_dir, f"test_report_{timestamp}.html")
        
        total_tests = test_result.testsRun
        passed_tests = total_tests - len(test_result.failures) - len(test_result.errors)
        failed_tests = len(test_result.failures)
        error_tests = len(test_result.errors)
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report - Label Conflict Detection System</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            opacity: 0.9;
            font-size: 1.1em;
        }}
        
        .summary {{
            padding: 30px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }}
        
        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid;
            transition: transform 0.2s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-card.success {{
            border-color: #28a745;
        }}
        
        .stat-card.failure {{
            border-color: #dc3545;
        }}
        
        .stat-card.error {{
            border-color: #ffc107;
        }}
        
        .stat-card.info {{
            border-color: #17a2b8;
        }}
        
        .stat-card h3 {{
            color: #6c757d;
            font-size: 0.9em;
            margin-bottom: 10px;
            text-transform: uppercase;
        }}
        
        .stat-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }}
        
        .progress-bar {{
            width: 100%;
            height: 30px;
            background: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            margin: 20px 0;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #28a745, #20c997);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            transition: width 0.5s ease;
        }}
        
        .section {{
            padding: 30px;
            border-top: 1px solid #e9ecef;
        }}
        
        .section h2 {{
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }}
        
        .test-case {{
            background: #f8f9fa;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 8px;
            border-left: 4px solid;
        }}
        
        .test-case.passed {{
            border-color: #28a745;
        }}
        
        .test-case.failed {{
            border-color: #dc3545;
        }}
        
        .test-case.error {{
            border-color: #ffc107;
        }}
        
        .test-case h3 {{
            color: #333;
            font-size: 1.1em;
            margin-bottom: 10px;
        }}
        
        .test-case .message {{
            background: white;
            padding: 10px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            color: #dc3545;
            white-space: pre-wrap;
        }}
        
        .badge {{
            display: inline-block;
            padding: 5px 10px;
            border-radius: 5px;
            font-size: 0.85em;
            font-weight: bold;
            margin-left: 10px;
        }}
        
        .badge.success {{
            background: #28a745;
            color: white;
        }}
        
        .badge.failure {{
            background: #dc3545;
            color: white;
        }}
        
        .badge.error {{
            background: #ffc107;
            color: #333;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
        }}
        
        @media print {{
            body {{
                background: white;
            }}
            
            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Test Report</h1>
            <p>Label Conflict Detection System</p>
            <p style="font-size: 0.9em; margin-top: 10px;">
                Generated: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            </p>
        </div>
        
        <div class="summary">
            <div class="stat-card info">
                <h3>Total Tests</h3>
                <div class="value">{total_tests}</div>
            </div>
            
            <div class="stat-card success">
                <h3>Passed</h3>
                <div class="value">{passed_tests}</div>
            </div>
            
            <div class="stat-card failure">
                <h3>Failed</h3>
                <div class="value">{failed_tests}</div>
            </div>
            
            <div class="stat-card error">
                <h3>Errors</h3>
                <div class="value">{error_tests}</div>
            </div>
            
            <div class="stat-card info">
                <h3>Execution Time</h3>
                <div class="value">{execution_time:.2f}s</div>
            </div>
            
            <div class="stat-card success">
                <h3>Success Rate</h3>
                <div class="value">{success_rate:.1f}%</div>
            </div>
        </div>
        
        <div style="padding: 0 30px;">
            <div class="progress-bar">
                <div class="progress-fill" style="width: {success_rate}%">
                    {success_rate:.1f}% Passed
                </div>
            </div>
        </div>
"""
        
        # Add failed tests section if any
        if test_result.failures:
            html_content += """
        <div class="section">
            <h2>❌ Failed Tests</h2>
"""
            for test, traceback in test_result.failures:
                test_name = str(test).split()[0]
                html_content += f"""
            <div class="test-case failed">
                <h3>{test_name} <span class="badge failure">FAILED</span></h3>
                <div class="message">{self._escape_html(traceback)}</div>
            </div>
"""
            html_content += """
        </div>
"""
        
        # Add error tests section if any
        if test_result.errors:
            html_content += """
        <div class="section">
            <h2>⚠️ Tests with Errors</h2>
"""
            for test, traceback in test_result.errors:
                test_name = str(test).split()[0]
                html_content += f"""
            <div class="test-case error">
                <h3>{test_name} <span class="badge error">ERROR</span></h3>
                <div class="message">{self._escape_html(traceback)}</div>
            </div>
"""
            html_content += """
        </div>
"""
        
        # Add success message if all tests passed
        if passed_tests == total_tests:
            html_content += """
        <div class="section">
            <h2>✅ All Tests Passed!</h2>
            <p style="color: #28a745; font-size: 1.2em; text-align: center; padding: 20px;">
                All {total_tests} tests completed successfully. The system is working as expected.
            </p>
        </div>
""".replace("{total_tests}", str(total_tests))
        
        html_content += f"""
        <div class="footer">
            <p>Label Conflict Detection System - Test Report</p>
            <p>Report generated at {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
    </div>
</body>
</html>
"""
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_path
    
    def generate_json_report(self, test_result: unittest.TestResult, 
                            execution_time: float) -> str:
        """
        Generate JSON test report
        
        Args:
            test_result: Test result object
            execution_time: Total execution time in seconds
            
        Returns:
            Path to generated JSON report
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(self.output_dir, f"test_report_{timestamp}.json")
        
        total_tests = test_result.testsRun
        passed_tests = total_tests - len(test_result.failures) - len(test_result.errors)
        
        report_data = {
            "metadata": {
                "generated_at": datetime.datetime.now().isoformat(),
                "execution_time_seconds": round(execution_time, 2)
            },
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": len(test_result.failures),
                "errors": len(test_result.errors),
                "success_rate": round(passed_tests / total_tests * 100, 2) if total_tests > 0 else 0
            },
            "failures": [
                {
                    "test_name": str(test).split()[0],
                    "traceback": traceback
                }
                for test, traceback in test_result.failures
            ],
            "errors": [
                {
                    "test_name": str(test).split()[0],
                    "traceback": traceback
                }
                for test, traceback in test_result.errors
            ]
        }
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return report_path
    
    @staticmethod
    def _escape_html(text: str) -> str:
        """Escape HTML special characters"""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#39;"))


def run_tests_with_report():
    """Run tests and generate comprehensive report"""
    import time
    from test_conflict_analyzer import run_test_suite
    
    print("Running tests and generating report...")
    print("="*60)
    
    # Run tests and measure time
    start_time = time.time()
    result = run_test_suite()
    execution_time = time.time() - start_time
    
    # Generate reports
    generator = TestReportGenerator()
    
    html_report = generator.generate_html_report(result, execution_time)
    json_report = generator.generate_json_report(result, execution_time)
    
    print("\n" + "="*60)
    print("REPORTS GENERATED")
    print("="*60)
    print(f"HTML Report: {html_report}")
    print(f"JSON Report: {json_report}")
    print("="*60)
    
    return result, html_report, json_report


if __name__ == "__main__":
    result, html_report, json_report = run_tests_with_report()
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)
