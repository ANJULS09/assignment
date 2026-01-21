"""Message system for agent-to-agent communication"""

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class Message:
    """JSON-serializable message for agent communication"""
    sender: str
    receiver: str
    message_type: str  # 'query', 'plan', 'research', 'validation', 'summary', 'error'
    content: Dict[str, Any]
    timestamp: str
    message_id: Optional[str] = None
    
    def to_json(self) -> str:
        """Convert message to JSON string"""
        return json.dumps(asdict(self), indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Message':
        """Create message from JSON string"""
        data = json.loads(json_str)
        return cls(**data)
    
    @classmethod
    def create(
        cls,
        sender: str,
        receiver: str,
        message_type: str,
        content: Dict[str, Any],
        message_id: Optional[str] = None
    ) -> 'Message':
        """Create a new message with timestamp"""
        if message_id is None:
            message_id = f"{sender}_{receiver}_{datetime.now().timestamp()}"
        
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=message_type,
            content=content,
            timestamp=datetime.now().isoformat(),
            message_id=message_id
        )

