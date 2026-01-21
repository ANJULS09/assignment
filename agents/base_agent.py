"""Base agent class for all agents in the system"""

from abc import ABC, abstractmethod
from typing import Optional
from .message import Message


class BaseAgent(ABC):
    """Base class for all agents in the research assistant system"""
    
    def __init__(self, agent_id: str, name: str):
        self.agent_id = agent_id
        self.name = name
        self.history: list[Message] = []
    
    @abstractmethod
    def process(self, message: Message) -> Message:
        """Process incoming message and return response"""
        pass
    
    def receive(self, message: Message) -> Message:
        """Receive and process a message, storing it in history"""
        if message.receiver != self.agent_id:
            raise ValueError(f"Message for {message.receiver} received by {self.agent_id}")
        
        self.history.append(message)
        response = self.process(message)
        self.history.append(response)
        return response
    
    def send(self, receiver: str, message_type: str, content: dict) -> Message:
        """Create and return a message to send"""
        return Message.create(
            sender=self.agent_id,
            receiver=receiver,
            message_type=message_type,
            content=content
        )
    
    def get_history(self) -> list[Message]:
        """Get message history for this agent"""
        return self.history

