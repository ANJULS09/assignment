"""User Agent - Accepts user queries"""

from .base_agent import BaseAgent
from .message import Message
from typing import Dict, Any


class UserAgent(BaseAgent):
    """Agent that accepts and validates user queries"""
    
    def __init__(self):
        super().__init__(agent_id="user", name="User Agent")
    
    def process(self, message: Message) -> Message:
        """Process user query - typically receives queries from external input"""
        # In practice, this would be called from outside
        # For now, we validate and format the query
        query = message.content.get("query", "")
        
        if not query or not isinstance(query, str):
            return self.send(
                receiver="user",
                message_type="error",
                content={"error": "Invalid query: query must be a non-empty string"}
            )
        
        # Format the query for the planner
        return self.send(
            receiver="planner",
            message_type="query",
            content={
                "query": query.strip(),
                "original_query": query.strip(),
                "user_id": message.content.get("user_id", "anonymous")
            }
        )
    
    def create_query(self, query: str, user_id: str = "anonymous") -> Message:
        """Create an initial query message from user input"""
        return Message.create(
            sender="user",
            receiver="user",  # First received by user agent itself
            message_type="query",
            content={"query": query, "user_id": user_id}
        )

