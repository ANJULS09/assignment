"""Summarizer Agent - Produces the final answer"""

from .base_agent import BaseAgent
from .message import Message
from typing import Dict, Any, List


class SummarizerAgent(BaseAgent):
    """Agent that synthesizes research into a final comprehensive answer"""
    
    def __init__(self):
        super().__init__(agent_id="summarizer", name="Summarizer Agent")
    
    def process(self, message: Message) -> Message:
        """Create final summary answer from validated research"""
        if message.message_type == "error":
            return self.send(
                receiver="user",
                message_type="error",
                content={"error": message.content.get("error", "Unknown error occurred")}
            )
        
        original_query = message.content.get("original_query", "")
        research_results = message.content.get("research_results", [])
        validation_results = message.content.get("validation_results", [])
        gaps = message.content.get("gaps", [])
        is_complete = message.content.get("is_complete", False)
        completeness_score = message.content.get("completeness_score", 0.0)
        
        # Synthesize the final answer
        final_answer = self._synthesize_answer(
            original_query,
            research_results,
            validation_results,
            gaps,
            is_complete
        )
        
        # Create metadata
        metadata = {
            "completeness_score": completeness_score,
            "is_complete": is_complete,
            "number_of_sources": sum(len(r.get("sources", [])) for r in research_results),
            "number_of_gaps": len(gaps),
            "validation_passed": all(v.get("is_valid", False) for v in validation_results)
        }
        
        return self.send(
            receiver="user",
            message_type="summary",
            content={
                "original_query": original_query,
                "answer": final_answer,
                "metadata": metadata,
                "gaps": gaps if gaps else None,
                "sources": self._collect_all_sources(research_results)
            }
        )
    
    def _synthesize_answer(
        self,
        query: str,
        research_results: List[Dict[str, Any]],
        validation_results: List[Dict[str, Any]],
        gaps: List[Dict[str, Any]],
        is_complete: bool
    ) -> str:
        """Synthesize research into a coherent, natural-sounding final answer"""
        
        # Organize findings by type/priority
        valid_results = []
        all_results = research_results
        
        for i, result in enumerate(research_results):
            if i < len(validation_results) and validation_results[i].get("is_valid", False):
                valid_results.append(result)
        
        # Use valid results if available, otherwise use all results
        results_to_use = valid_results if valid_results else all_results
        
        if not results_to_use:
            return "I apologize, but I wasn't able to gather sufficient research on this topic. Could you try rephrasing your query?"
        
        # Synthesize all findings into a cohesive answer
        all_findings_text = []
        key_themes = []
        
        for result in results_to_use:
            findings = result.get("findings", "").strip()
            if findings:
                all_findings_text.append(findings)
                # Extract key themes
                key_points = self._extract_key_points(findings)
                key_themes.extend(key_points[:2])  # Get top 2 from each
        
        if not all_findings_text:
            return "I gathered some information, but I wasn't able to synthesize it into a comprehensive answer."
        
        # Combine findings naturally, removing duplicates and redundancy
        combined_findings = self._merge_findings(all_findings_text)
        
        # Build natural, conversational answer
        answer_parts = []
        
        # Check query type to determine natural opening
        query_lower = query.lower()
        is_question = query.strip().endswith("?")
        
        # Natural opening based on query type
        if "what is" in query_lower or "what are" in query_lower:
            # Definition query - start directly but naturally
            opening = combined_findings
        elif "how" in query_lower or "why" in query_lower:
            # Process/explanation query - can be more conversational
            opening = combined_findings
        else:
            # General query
            opening = combined_findings
        
        answer_parts.append(opening)
        
        # Check if we need to add more unique information from other findings
        if len(all_findings_text) > 1:
            # Find unique sentences from other findings
            main_sentences = set(opening.split(". "))
            additional_info = []
            
            for finding_text in all_findings_text[1:]:
                sentences = finding_text.split(". ")
                for sentence in sentences:
                    sentence = sentence.strip()
                    if sentence and len(sentence) > 40:
                        # Check similarity with main content
                        main_words = set(word.lower() for word in opening.split() if len(word) > 3)
                        sent_words = set(word.lower() for word in sentence.split() if len(word) > 3)
                        
                        # If sentence shares less than 60% of words, it's likely unique
                        if len(sent_words) > 0:
                            overlap = len(main_words & sent_words) / len(sent_words)
                            if overlap < 0.6 and sentence not in main_sentences:
                                additional_info.append(sentence)
                                if len(additional_info) >= 2:
                                    break
                if len(additional_info) >= 2:
                    break
            
            # Add unique information naturally
            if additional_info:
                answer_parts.append(" ")
                answer_parts.append(" ".join(additional_info[:2]))
        
        # Add contextual closing if appropriate
        if "how" in query_lower or "work" in query_lower or "function" in query_lower:
            # Don't add if we already covered it
            if "application" not in combined_findings.lower() and "use" not in combined_findings.lower():
                answer_parts.append(" These capabilities make neural networks powerful tools across many applications.")
        
        # Ensure proper ending
        final_text = "".join(answer_parts).strip()
        if not final_text.endswith((".", "!", "?")):
            final_text += "."
        
        return final_text
    
    def _extract_key_points(self, text: str, max_length: int = 100) -> List[str]:
        """Extract key points from text"""
        # Simple extraction (in production, would use NLP techniques)
        sentences = text.split(". ")
        key_points = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 30 and len(sentence) < max_length:
                if any(keyword in sentence.lower() for keyword in ["is", "are", "includes", "involves", "key", "important"]):
                    key_points.append(sentence.rstrip("."))
        
        return key_points[:5]  # Return top 5 key points
    
    def _merge_findings(self, findings_list: List[str]) -> str:
        """Merge multiple findings into a single coherent text, removing redundancy"""
        if not findings_list:
            return ""
        
        if len(findings_list) == 1:
            text = findings_list[0].strip()
            if not text.endswith((".", "!", "?")):
                text += "."
            return text
        
        # Find the most comprehensive finding as the base
        base_finding = max(findings_list, key=len).strip()
        other_findings = [f.strip() for f in findings_list if f.strip() != base_finding]
        
        # Normalize base finding
        merged = base_finding
        if not merged.endswith((".", "!", "?")):
            merged += "."
        
        # Track sentences we've already included to avoid repetition
        included_sentences = set()
        base_sentences = base_finding.split(". ")
        for sent in base_sentences:
            sent_clean = sent.strip().lower()
            if sent_clean:
                included_sentences.add(sent_clean[:100])  # Use first 100 chars as key
        
        # Extract unique sentences from other findings
        unique_additions = []
        for other in other_findings:
            if not other:
                continue
                
            other_sentences = other.split(". ")
            for sentence in other_sentences:
                sentence = sentence.strip()
                if not sentence or len(sentence) < 30:
                    continue
                
                # Create a signature for this sentence
                sent_key = sentence.lower()[:100]
                
                # Check if we've seen something very similar
                is_duplicate = False
                for included in included_sentences:
                    # Simple similarity check: if more than 80% of words overlap, it's likely a duplicate
                    included_words = set(w for w in included.split() if len(w) > 3)
                    sent_words = set(w for w in sent_key.split() if len(w) > 3)
                    if len(sent_words) > 0:
                        overlap_ratio = len(included_words & sent_words) / len(sent_words)
                        if overlap_ratio > 0.8:
                            is_duplicate = True
                            break
                
                if not is_duplicate:
                    unique_additions.append(sentence)
                    included_sentences.add(sent_key)
                    if len(unique_additions) >= 3:  # Limit additions
                        break
            
            if len(unique_additions) >= 3:
                break
        
        # Add unique sentences naturally
        if unique_additions:
            # Add them with proper spacing
            merged += " " + " ".join(unique_additions[:2])  # Add up to 2 unique sentences
        
        # Clean up: normalize whitespace
        merged = " ".join(merged.split())
        
        # Ensure proper ending
        if not merged.endswith((".", "!", "?")):
            merged += "."
        
        return merged
    
    def _create_conclusion(self, query: str, results: List[Dict[str, Any]]) -> str:
        """Create a natural conclusion (not currently used in new format)"""
        # This method is kept for compatibility but the new format doesn't use separate conclusions
        return ""
    
    def _collect_all_sources(self, research_results: List[Dict[str, Any]]) -> List[str]:
        """Collect all unique sources from research results"""
        all_sources = []
        seen = set()
        
        for result in research_results:
            sources = result.get("sources", [])
            for source in sources:
                if source not in seen:
                    all_sources.append(source)
                    seen.add(source)
        
        return all_sources

