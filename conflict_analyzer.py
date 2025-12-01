"""
Label Conflict Detection and Resolution System

This module provides comprehensive functionality for:
1. Identifying label conflicts in multi-annotator datasets
2. Analyzing the causes of disagreements
3. Suggesting resolved labels with confidence reasoning
"""

import json
import logging
from typing import Dict, List, Tuple, Any, Optional
from collections import Counter
from dataclasses import dataclass, asdict
from enum import Enum


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ConflictReason(Enum):
    """Enumeration of possible conflict reasons"""
    AMBIGUOUS_TEXT = "ambiguous_text"
    MIXED_SENTIMENT = "mixed_sentiment"
    MULTIPLE_ASPECTS = "multiple_aspects"
    UNCLEAR_GUIDELINES = "unclear_guidelines"
    SUBJECTIVE_INTERPRETATION = "subjective_interpretation"
    NO_CONFLICT = "no_conflict"


@dataclass
class AnnotatorLabel:
    """Represents a single annotator's label"""
    annotator: str
    intent: str
    urgency: str
    
    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary format"""
        return {
            "annotator": self.annotator,
            "label": f"{self.intent}:{self.urgency}"
        }
    
    def get_combined_label(self) -> str:
        """Get combined intent:urgency label"""
        return f"{self.intent}:{self.urgency}"


@dataclass
class ConflictAnalysis:
    """Represents the analysis of a conflict"""
    id: str
    text: str
    labels: List[Dict[str, str]]
    is_conflict: bool
    conflict_reason: Optional[str]
    suggested_label: str
    confidence_score: float = 0.0
    reasoning: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format for JSON output"""
        return {
            "id": self.id,
            "text": self.text,
            "labels": self.labels,
            "is_conflict": self.is_conflict,
            "conflict_reason": self.conflict_reason,
            "suggested_label": self.suggested_label,
            "confidence_score": round(self.confidence_score, 2),
            "reasoning": self.reasoning
        }


class ConflictAnalyzer:
    """Main class for analyzing label conflicts"""
    
    # Keywords for detecting different types of conflicts
    AMBIGUOUS_KEYWORDS = [
        "but", "however", "although", "yet", "though", "meanwhile",
        "on the other hand", "at the same time"
    ]
    
    MULTI_ASPECT_KEYWORDS = [
        "and", "also", "additionally", "plus", "as well as",
        "furthermore", "moreover"
    ]
    
    URGENCY_INDICATORS = {
        "critical": ["crash", "won't open", "blank", "failed", "error", "locked"],
        "high": ["refund", "charged", "locked", "cannot", "didn't go through"],
        "medium": ["cancel", "delete", "change", "failed", "denied"],
        "low": ["inquiry", "know", "tell me", "what is", "how do"]
    }
    
    INTENT_PATTERNS = {
        "billing_issue": ["payment", "refund", "charged", "billing", "charge"],
        "bug_report": ["crash", "error", "blank", "won't open", "failed", "shows"],
        "account_issue": ["account", "login", "password", "locked", "delete", "cancel"],
        "subscription_issue": ["subscription", "auto-renewal", "benefits"],
        "general_inquiry": ["inquiry", "know", "tell me", "what is", "how"]
    }
    
    def __init__(self):
        """Initialize the conflict analyzer"""
        self.conflicts_found = 0
        self.total_samples = 0
    
    def load_dataset(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Load JSONL dataset from file
        
        Args:
            filepath: Path to the JSONL file
            
        Returns:
            List of parsed JSON objects
        """
        logger.info(f"Loading dataset from {filepath}")
        samples = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line:
                        try:
                            samples.append(json.loads(line))
                        except json.JSONDecodeError as e:
                            logger.error(f"Error parsing line {line_num}: {e}")
            
            logger.info(f"Successfully loaded {len(samples)} samples")
            return samples
            
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
            raise
    
    def detect_conflict(self, annotations: List[Dict[str, str]]) -> Tuple[bool, str]:
        """
        Detect if there's a conflict among annotators
        
        Args:
            annotations: List of annotation dictionaries
            
        Returns:
            Tuple of (is_conflict, conflict_type)
            conflict_type can be "intent", "urgency", or "both"
        """
        if not annotations:
            return False, "none"
        
        intents = [ann["intent"] for ann in annotations]
        urgencies = [ann["urgency"] for ann in annotations]
        
        intent_conflict = len(set(intents)) > 1
        urgency_conflict = len(set(urgencies)) > 1
        
        if intent_conflict and urgency_conflict:
            return True, "both"
        elif intent_conflict:
            return True, "intent"
        elif urgency_conflict:
            return True, "urgency"
        else:
            return False, "none"
    
    def analyze_conflict_reason(self, text: str, annotations: List[Dict[str, str]], 
                                conflict_type: str) -> str:
        """
        Analyze the reason for the conflict
        
        Args:
            text: The text being annotated
            annotations: List of annotations
            conflict_type: Type of conflict (intent, urgency, both)
            
        Returns:
            Detailed explanation of the conflict reason
        """
        text_lower = text.lower()
        reasons = []
        
        # Check for ambiguous text (contradictory conjunctions)
        if any(keyword in text_lower for keyword in self.AMBIGUOUS_KEYWORDS):
            reasons.append("The text contains contradictory or contrasting elements "
                          "(e.g., 'but', 'however') that may lead to different interpretations.")
        
        # Check for multiple aspects
        if any(keyword in text_lower for keyword in self.MULTI_ASPECT_KEYWORDS):
            reasons.append("The text mentions multiple aspects or issues, "
                          "making it difficult to assign a single primary label.")
        
        # Analyze specific conflict types
        if "intent" in conflict_type:
            # Count how many intent patterns match
            matching_intents = []
            for intent, keywords in self.INTENT_PATTERNS.items():
                if any(kw in text_lower for kw in keywords):
                    matching_intents.append(intent)
            
            if len(matching_intents) > 1:
                reasons.append(f"The text contains keywords matching multiple intents: "
                              f"{', '.join(matching_intents)}. This creates ambiguity "
                              f"in determining the primary issue.")
            else:
                reasons.append("Annotators may have interpreted the primary intent differently "
                              "based on their understanding of priority or context.")
        
        if "urgency" in conflict_type:
            # Check if text has mixed urgency indicators
            urgency_matches = []
            for urgency, indicators in self.URGENCY_INDICATORS.items():
                if any(ind in text_lower for ind in indicators):
                    urgency_matches.append(urgency)
            
            if len(urgency_matches) > 1:
                reasons.append(f"The text contains urgency indicators for multiple levels: "
                              f"{', '.join(urgency_matches)}. Different annotators may "
                              f"prioritize different aspects when assessing urgency.")
            else:
                reasons.append("The urgency assessment is subjective. Annotators may have "
                              "different thresholds for what constitutes each urgency level.")
        
        # If no specific reasons found, provide general explanation
        if not reasons:
            reasons.append("The conflict likely stems from subjective interpretation or "
                          "inconsistent application of annotation guidelines. The text "
                          "may fall into a borderline category.")
        
        return " ".join(reasons)
    
    def suggest_resolved_label(self, text: str, annotations: List[Dict[str, str]], 
                               conflict_type: str) -> Tuple[str, float, str]:
        """
        Suggest a resolved label using intelligent reasoning
        
        Args:
            text: The text being annotated
            annotations: List of annotations
            conflict_type: Type of conflict
            
        Returns:
            Tuple of (suggested_label, confidence_score, reasoning)
        """
        text_lower = text.lower()
        
        # Extract all labels
        intents = [ann["intent"] for ann in annotations]
        urgencies = [ann["urgency"] for ann in annotations]
        
        # Count occurrences
        intent_counter = Counter(intents)
        urgency_counter = Counter(urgencies)
        
        # Determine intent
        if "intent" in conflict_type:
            # Use contextual analysis, not just majority vote
            intent_reasoning = []
            
            # Check for primary issue indicators
            primary_scores = {}
            for intent, keywords in self.INTENT_PATTERNS.items():
                score = sum(1 for kw in keywords if kw in text_lower)
                if score > 0:
                    primary_scores[intent] = score
            
            if primary_scores:
                # Get intent with highest keyword match
                suggested_intent = max(primary_scores, key=primary_scores.get)
                intent_reasoning.append(f"Text analysis shows strongest match with '{suggested_intent}' "
                                       f"based on keyword presence")
            else:
                # Fall back to majority vote
                suggested_intent = intent_counter.most_common(1)[0][0]
                intent_reasoning.append(f"Using majority vote: '{suggested_intent}' "
                                       f"({intent_counter[suggested_intent]}/{len(intents)} annotators)")
            
            # Calculate confidence for intent
            if primary_scores:
                max_score = primary_scores[suggested_intent]
                total_score = sum(primary_scores.values())
                intent_confidence = max_score / total_score if total_score > 0 else 0.5
            else:
                intent_confidence = intent_counter[suggested_intent] / len(intents)
        else:
            suggested_intent = intents[0]
            intent_confidence = 1.0
            intent_reasoning = [f"All annotators agreed on '{suggested_intent}'"]
        
        # Determine urgency
        if "urgency" in conflict_type:
            urgency_reasoning = []
            
            # Analyze urgency based on keywords
            urgency_scores = {}
            for urgency, indicators in self.URGENCY_INDICATORS.items():
                score = sum(1 for ind in indicators if ind in text_lower)
                if score > 0:
                    urgency_scores[urgency] = score
            
            if urgency_scores:
                # Get urgency with highest keyword match
                suggested_urgency = max(urgency_scores, key=urgency_scores.get)
                urgency_reasoning.append(f"Text analysis indicates '{suggested_urgency}' urgency "
                                        f"based on keyword indicators")
            else:
                # Fall back to majority vote
                suggested_urgency = urgency_counter.most_common(1)[0][0]
                urgency_reasoning.append(f"Using majority vote: '{suggested_urgency}' "
                                        f"({urgency_counter[suggested_urgency]}/{len(urgencies)} annotators)")
            
            # Calculate confidence for urgency
            if urgency_scores:
                max_score = urgency_scores[suggested_urgency]
                total_score = sum(urgency_scores.values())
                urgency_confidence = max_score / total_score if total_score > 0 else 0.5
            else:
                urgency_confidence = urgency_counter[suggested_urgency] / len(urgencies)
        else:
            suggested_urgency = urgencies[0]
            urgency_confidence = 1.0
            urgency_reasoning = [f"All annotators agreed on '{suggested_urgency}' urgency"]
        
        # Combine results
        suggested_label = f"{suggested_intent}:{suggested_urgency}"
        
        # Calculate overall confidence
        confidence_score = (intent_confidence + urgency_confidence) / 2
        
        # Build reasoning
        reasoning_parts = []
        reasoning_parts.extend(intent_reasoning)
        reasoning_parts.extend(urgency_reasoning)
        
        # Add context about conflict
        if conflict_type != "none":
            intent_dist = ", ".join([f"{k}: {v}" for k, v in intent_counter.most_common()])
            urgency_dist = ", ".join([f"{k}: {v}" for k, v in urgency_counter.most_common()])
            reasoning_parts.append(f"Intent distribution: [{intent_dist}]")
            reasoning_parts.append(f"Urgency distribution: [{urgency_dist}]")
        
        reasoning = ". ".join(reasoning_parts) + "."
        
        return suggested_label, confidence_score, reasoning
    
    def analyze_sample(self, sample: Dict[str, Any]) -> ConflictAnalysis:
        """
        Analyze a single sample for conflicts
        
        Args:
            sample: A single sample from the dataset
            
        Returns:
            ConflictAnalysis object
        """
        sample_id = sample.get("id", "unknown")
        text = sample.get("text", "")
        annotations = sample.get("annotations", [])
        
        # Create annotator labels
        annotator_labels = []
        for ann in annotations:
            annotator_labels.append({
                "annotator": ann.get("annotator", "unknown"),
                "label": f"{ann.get('intent', 'unknown')}:{ann.get('urgency', 'unknown')}"
            })
        
        # Detect conflict
        is_conflict, conflict_type = self.detect_conflict(annotations)
        
        # Analyze reason if there's a conflict
        if is_conflict:
            conflict_reason = self.analyze_conflict_reason(text, annotations, conflict_type)
        else:
            conflict_reason = None
        
        # Suggest resolved label
        suggested_label, confidence_score, reasoning = self.suggest_resolved_label(
            text, annotations, conflict_type
        )
        
        return ConflictAnalysis(
            id=sample_id,
            text=text,
            labels=annotator_labels,
            is_conflict=is_conflict,
            conflict_reason=conflict_reason,
            suggested_label=suggested_label,
            confidence_score=confidence_score,
            reasoning=reasoning
        )
    
    def process_dataset(self, samples: List[Dict[str, Any]]) -> List[ConflictAnalysis]:
        """
        Process entire dataset and analyze all samples
        
        Args:
            samples: List of samples from dataset
            
        Returns:
            List of ConflictAnalysis objects
        """
        logger.info(f"Processing {len(samples)} samples...")
        results = []
        
        for i, sample in enumerate(samples, 1):
            try:
                analysis = self.analyze_sample(sample)
                results.append(analysis)
                
                if analysis.is_conflict:
                    self.conflicts_found += 1
                
                if i % 10 == 0:
                    logger.info(f"Processed {i}/{len(samples)} samples, "
                               f"found {self.conflicts_found} conflicts")
            
            except Exception as e:
                logger.error(f"Error processing sample {sample.get('id', 'unknown')}: {e}")
        
        self.total_samples = len(samples)
        logger.info(f"Processing complete. Found {self.conflicts_found} conflicts "
                   f"in {self.total_samples} samples "
                   f"({100*self.conflicts_found/self.total_samples:.1f}%)")
        
        return results
    
    def save_results(self, results: List[ConflictAnalysis], output_file: str):
        """
        Save analysis results to JSONL file
        
        Args:
            results: List of ConflictAnalysis objects
            output_file: Path to output file
        """
        logger.info(f"Saving results to {output_file}")
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                for result in results:
                    f.write(json.dumps(result.to_dict(), ensure_ascii=False) + '\n')
            
            logger.info(f"Successfully saved {len(results)} results")
        
        except Exception as e:
            logger.error(f"Error saving results: {e}")
            raise
    
    def save_conflicts_only(self, results: List[ConflictAnalysis], output_file: str):
        """
        Save only conflict samples to a separate file
        
        Args:
            results: List of ConflictAnalysis objects
            output_file: Path to output file
        """
        conflicts = [r for r in results if r.is_conflict]
        logger.info(f"Saving {len(conflicts)} conflict samples to {output_file}")
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                for result in conflicts:
                    f.write(json.dumps(result.to_dict(), ensure_ascii=False) + '\n')
            
            logger.info(f"Successfully saved {len(conflicts)} conflict samples")
        
        except Exception as e:
            logger.error(f"Error saving conflicts: {e}")
            raise
    
    def generate_summary(self, results: List[ConflictAnalysis]) -> Dict[str, Any]:
        """
        Generate a summary of the analysis
        
        Args:
            results: List of ConflictAnalysis objects
            
        Returns:
            Dictionary containing summary statistics
        """
        conflicts = [r for r in results if r.is_conflict]
        
        # Calculate statistics
        total = len(results)
        num_conflicts = len(conflicts)
        conflict_rate = num_conflicts / total if total > 0 else 0
        
        # Average confidence scores
        avg_confidence_all = sum(r.confidence_score for r in results) / total if total > 0 else 0
        avg_confidence_conflicts = sum(r.confidence_score for r in conflicts) / num_conflicts if num_conflicts > 0 else 0
        
        # Conflict reasons distribution
        reason_dist = {}
        for r in conflicts:
            if r.conflict_reason:
                # Extract primary reason (first sentence)
                primary_reason = r.conflict_reason.split('.')[0]
                reason_dist[primary_reason] = reason_dist.get(primary_reason, 0) + 1
        
        summary = {
            "total_samples": total,
            "conflict_samples": num_conflicts,
            "agreement_samples": total - num_conflicts,
            "conflict_rate": round(conflict_rate, 4),
            "average_confidence_all": round(avg_confidence_all, 4),
            "average_confidence_conflicts": round(avg_confidence_conflicts, 4),
            "conflict_reasons_distribution": reason_dist
        }
        
        return summary


def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Analyze label conflicts in annotated datasets'
    )
    parser.add_argument(
        'input_file',
        help='Path to input JSONL file'
    )
    parser.add_argument(
        '--output',
        default='analyzed_results.jsonl',
        help='Path to output JSONL file (default: analyzed_results.jsonl)'
    )
    parser.add_argument(
        '--conflicts-only',
        default='conflicts_only.jsonl',
        help='Path to conflicts-only output file (default: conflicts_only.jsonl)'
    )
    parser.add_argument(
        '--summary',
        default='analysis_summary.json',
        help='Path to summary JSON file (default: analysis_summary.json)'
    )
    
    args = parser.parse_args()
    
    # Initialize analyzer
    analyzer = ConflictAnalyzer()
    
    # Load dataset
    samples = analyzer.load_dataset(args.input_file)
    
    # Process dataset
    results = analyzer.process_dataset(samples)
    
    # Save results
    analyzer.save_results(results, args.output)
    analyzer.save_conflicts_only(results, args.conflicts_only)
    
    # Generate and save summary
    summary = analyzer.generate_summary(results)
    with open(args.summary, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Analysis complete!")
    logger.info(f"All results saved to: {args.output}")
    logger.info(f"Conflicts only saved to: {args.conflicts_only}")
    logger.info(f"Summary saved to: {args.summary}")
    
    print("\n" + "="*60)
    print("ANALYSIS SUMMARY")
    print("="*60)
    print(f"Total samples: {summary['total_samples']}")
    print(f"Conflict samples: {summary['conflict_samples']}")
    print(f"Agreement samples: {summary['agreement_samples']}")
    print(f"Conflict rate: {summary['conflict_rate']*100:.2f}%")
    print(f"Average confidence (all): {summary['average_confidence_all']:.2f}")
    print(f"Average confidence (conflicts): {summary['average_confidence_conflicts']:.2f}")
    print("="*60)


if __name__ == "__main__":
    main()
