"""Planner Agent - Breaks queries into subtasks"""

from .base_agent import BaseAgent
from .message import Message
from typing import Dict, Any, List
import json


class PlannerAgent(BaseAgent):
    """Agent that breaks down user queries into researchable subtasks"""
    
    def __init__(self):
        super().__init__(agent_id="planner", name="Planner Agent")
    
    def process(self, message: Message) -> Message:
        """Break down query into subtasks"""
        query = message.content.get("query", "")
        original_query = message.content.get("original_query", query)
        
        if not query:
            return self.send(
                receiver="research",
                message_type="error",
                content={"error": "No query provided to planner"}
            )
        
        # Break down the query into research subtasks
        subtasks = self._plan_research(query)
        
        return self.send(
            receiver="research",
            message_type="plan",
            content={
                "original_query": original_query,
                "subtasks": subtasks,
                "query": query
            }
        )
    
    def _plan_research(self, query: str) -> List[Dict[str, Any]]:
        """Break down query into actionable research subtasks"""
        query_lower = query.lower()
        
        # Simple keyword-based planning (in production, would use LLM)
        # For demonstration, create subtasks based on query complexity
        
        subtasks = []
        
        # Extract key topics/entities
        if "what is" in query_lower or "what are" in query_lower:
            # Definition/explanation query
            topic = query.replace("what is", "").replace("what are", "").strip().rstrip("?")
            subtasks.append({
                "id": "task_1",
                "task": f"Define and explain: {topic}",
                "type": "definition",
                "priority": 1
            })
            subtasks.append({
                "id": "task_2",
                "task": f"Find key characteristics of: {topic}",
                "type": "characteristics",
                "priority": 2
            })
        elif "how does" in query_lower or "how do" in query_lower:
            # Process/mechanism query
            topic = query.replace("how does", "").replace("how do", "").strip().rstrip("?")
            subtasks.append({
                "id": "task_1",
                "task": f"Explain the mechanism/process of: {topic}",
                "type": "process",
                "priority": 1
            })
            subtasks.append({
                "id": "task_2",
                "task": f"Find examples and use cases for: {topic}",
                "type": "examples",
                "priority": 2
            })
        elif "compare" in query_lower:
            # Comparison query
            parts = query.replace("compare", "").strip().rstrip("?").split(" and ")
            if len(parts) >= 2:
                subtasks.append({
                    "id": "task_1",
                    "task": f"Research: {parts[0].strip()}",
                    "type": "research",
                    "priority": 1
                })
                subtasks.append({
                    "id": "task_2",
                    "task": f"Research: {parts[1].strip()}",
                    "type": "research",
                    "priority": 1
                })
                subtasks.append({
                    "id": "task_3",
                    "task": "Compare and contrast the findings",
                    "type": "comparison",
                    "priority": 2
                })
        else:
            # General research query
            subtasks.append({
                "id": "task_1",
                "task": f"Research topic: {query}",
                "type": "general",
                "priority": 1
            })
            subtasks.append({
                "id": "task_2",
                "task": f"Find relevant details and context for: {query}",
                "type": "details",
                "priority": 2
            })
        
        # Always add a comprehensive research task
        if len(subtasks) == 0:
            subtasks.append({
                "id": "task_1",
                "task": f"Comprehensive research on: {query}",
                "type": "comprehensive",
                "priority": 1
            })
        
        return subtasks

