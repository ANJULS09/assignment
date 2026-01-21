"""Validator Agent - Checks correctness and identifies gaps"""

from .base_agent import BaseAgent
from .message import Message
from typing import Dict, Any, List


class ValidatorAgent(BaseAgent):
    """Agent that validates research results and identifies gaps"""
    
    def __init__(self):
        super().__init__(agent_id="validator", name="Validator Agent")
    
    def process(self, message: Message) -> Message:
        """Validate research results and check for gaps"""
        if message.message_type == "error":
            return self.send(
                receiver="summarizer",
                message_type="error",
                content={"error": message.content.get("error", "Unknown error")}
            )
        
        original_query = message.content.get("original_query", "")
        research_results = message.content.get("research_results", [])
        subtasks = message.content.get("subtasks", [])
        
        if not research_results:
            return self.send(
                receiver="summarizer",
                message_type="error",
                content={"error": "No research results to validate"}
            )
        
        # Validate each research result
        validation_results = []
        gaps = []
        
        for result in research_results:
            validation = self._validate_result(result, original_query)
            validation_results.append(validation)
            
            if not validation["is_valid"] or validation["confidence"] < 0.7:
                gaps.append({
                    "subtask_id": result.get("subtask_id"),
                    "subtask": result.get("subtask"),
                    "issue": validation.get("issue", "Low confidence or incomplete information"),
                    "recommendation": validation.get("recommendation", "Additional research needed")
                })
        
        # Check for overall completeness
        completeness_check = self._check_completeness(original_query, research_results, subtasks)
        
        return self.send(
            receiver="summarizer",
            message_type="validation",
            content={
                "original_query": original_query,
                "research_results": research_results,
                "validation_results": validation_results,
                "gaps": gaps,
                "is_complete": completeness_check["is_complete"],
                "completeness_score": completeness_check["score"],
                "recommendations": completeness_check.get("recommendations", [])
            }
        )
    
    def _validate_result(self, result: Dict[str, Any], original_query: str) -> Dict[str, Any]:
        """Validate a single research result"""
        findings = result.get("findings", "")
        confidence = result.get("confidence", 0.5)
        sources = result.get("sources", [])
        
        # Validation checks
        is_valid = True
        issues = []
        
        # Check if findings exist and are substantial
        if not findings or len(findings.strip()) < 50:
            is_valid = False
            issues.append("Findings are too brief or missing")
        
        # Check confidence level
        if confidence < 0.6:
            is_valid = False
            issues.append(f"Low confidence score: {confidence}")
        
        # Check for sources
        if not sources or len(sources) < 2:
            is_valid = False
            issues.append("Insufficient source references")
        
        # Check relevance to original query
        relevance = self._check_relevance(findings, original_query)
        if relevance < 0.6:
            is_valid = False
            issues.append("Findings may not be fully relevant to the query")
        
        validation_result = {
            "is_valid": is_valid,
            "confidence": confidence,
            "relevance": relevance,
            "sources_count": len(sources),
            "findings_length": len(findings),
            "issue": "; ".join(issues) if issues else None
        }
        
        if not is_valid:
            validation_result["recommendation"] = "Consider additional research or verification"
        else:
            validation_result["recommendation"] = "Result is valid and can be used"
        
        return validation_result
    
    def _check_relevance(self, findings: str, query: str) -> float:
        """Check how relevant findings are to the query"""
        # Simple keyword-based relevance (in production, would use semantic similarity)
        query_lower = query.lower()
        findings_lower = findings.lower()
        
        # Extract key terms from query
        query_terms = set(word for word in query_lower.split() if len(word) > 3)
        
        # Count matching terms
        matches = sum(1 for term in query_terms if term in findings_lower)
        
        if len(query_terms) == 0:
            return 1.0
        
        relevance = matches / len(query_terms)
        return min(relevance, 1.0)
    
    def _check_completeness(self, query: str, results: List[Dict[str, Any]], subtasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check if research is complete for the query"""
        # Check if all subtasks were researched
        researched_subtasks = len(results)
        total_subtasks = len(subtasks)
        
        completeness_ratio = researched_subtasks / total_subtasks if total_subtasks > 0 else 1.0
        
        # Calculate overall completeness score
        scores = []
        for result in results:
            validation = self._validate_result(result, query)
            scores.append(validation["confidence"] * validation["relevance"])
        
        avg_score = sum(scores) / len(scores) if scores else 0.5
        
        overall_score = (completeness_ratio * 0.4) + (avg_score * 0.6)
        
        recommendations = []
        if completeness_ratio < 1.0:
            recommendations.append(f"Only {researched_subtasks}/{total_subtasks} subtasks completed")
        
        if avg_score < 0.7:
            recommendations.append("Some research results have low confidence or relevance")
        
        return {
            "is_complete": overall_score >= 0.7 and completeness_ratio >= 0.8,
            "score": overall_score,
            "completeness_ratio": completeness_ratio,
            "recommendations": recommendations
        }

