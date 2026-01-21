"""Orchestrator for the 5-agent research assistant system"""

from agents import (
    UserAgent,
    PlannerAgent,
    ResearchAgent,
    ValidatorAgent,
    SummarizerAgent
)
from agents.message import Message
from typing import Dict, Any
import json


class ResearchAssistantOrchestrator:
    """Orchestrates the flow of messages between agents"""
    
    def __init__(self):
        """Initialize all agents"""
        self.user_agent = UserAgent()
        self.planner_agent = PlannerAgent()
        self.research_agent = ResearchAgent()
        self.validator_agent = ValidatorAgent()
        self.summarizer_agent = SummarizerAgent()
        
        self.agents = {
            "user": self.user_agent,
            "planner": self.planner_agent,
            "research": self.research_agent,
            "validator": self.validator_agent,
            "summarizer": self.summarizer_agent
        }
        
        self.message_log: list[Message] = []
    
    def process_query(self, query: str, user_id: str = "anonymous", verbose: bool = True) -> Dict[str, Any]:
        """
        Process a user query through the entire agent pipeline
        
        Flow: User -> Planner -> Research -> Validator -> Summarizer -> User
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"Processing Query: {query}")
            print(f"{'='*80}\n")
        
        # Step 1: User Agent receives query
        initial_message = self.user_agent.create_query(query, user_id)
        self.message_log.append(initial_message)
        if verbose:
            print(f"[USER] Received query: {query[:60]}...")
        
        # User agent processes and sends to planner
        user_response = self.user_agent.process(initial_message)
        self.message_log.append(user_response)
        if verbose:
            print(f"[USER → PLANNER] Query forwarded to planner")
        
        # Step 2: Planner Agent breaks down query
        planner_response = self.planner_agent.receive(user_response)
        self.message_log.append(planner_response)
        subtasks = planner_response.content.get("subtasks", [])
        if verbose:
            print(f"[PLANNER → RESEARCH] Created {len(subtasks)} subtasks")
            for i, task in enumerate(subtasks, 1):
                print(f"  {i}. {task['task']}")
        
        # Step 3: Research Agent conducts research
        research_response = self.research_agent.receive(planner_response)
        self.message_log.append(research_response)
        research_count = len(research_response.content.get("research_results", []))
        if verbose:
            print(f"[RESEARCH → VALIDATOR] Completed research on {research_count} subtasks")
        
        # Step 4: Validator Agent validates research
        validator_response = self.validator_agent.receive(research_response)
        self.message_log.append(validator_response)
        validation_results = validator_response.content.get("validation_results", [])
        valid_count = sum(1 for v in validation_results if v.get("is_valid", False))
        if verbose:
            print(f"[VALIDATOR → SUMMARIZER] Validated {valid_count}/{len(validation_results)} results")
        gaps = validator_response.content.get("gaps", [])
        if verbose and gaps:
            print(f"  Found {len(gaps)} gaps in research")
        
        # Step 5: Summarizer Agent creates final answer
        final_response = self.summarizer_agent.receive(validator_response)
        self.message_log.append(final_response)
        if verbose:
            print(f"[SUMMARIZER → USER] Final answer generated")
        
        if verbose:
            print(f"\n{'='*80}")
            print("Processing Complete!")
            print(f"{'='*80}\n")
        
        # Return structured result
        return {
            "query": query,
            "answer": final_response.content.get("answer", ""),
            "metadata": final_response.content.get("metadata", {}),
            "gaps": final_response.content.get("gaps"),
            "sources": final_response.content.get("sources", []),
            "message_flow": self._get_message_flow_summary()
        }
    
    def _get_message_flow_summary(self) -> list[Dict[str, str]]:
        """Get a summary of message flow"""
        flow = []
        for msg in self.message_log:
            flow.append({
                "from": msg.sender,
                "to": msg.receiver,
                "type": msg.message_type,
                "timestamp": msg.timestamp
            })
        return flow
    
    def get_message_log_json(self) -> str:
        """Get all messages as JSON for inspection"""
        messages_json = [json.loads(msg.to_json()) for msg in self.message_log]
        return json.dumps(messages_json, indent=2)
    
    def print_message_flow(self):
        """Print the message flow between agents"""
        print("\n" + "="*80)
        print("MESSAGE FLOW")
        print("="*80)
        for i, msg in enumerate(self.message_log, 1):
            print(f"\n{i}. {msg.sender.upper()} → {msg.receiver.upper()}")
            print(f"   Type: {msg.message_type}")
            print(f"   Time: {msg.timestamp}")
            if msg.message_type == "error":
                print(f"   Error: {msg.content.get('error', 'Unknown')}")
        print("="*80 + "\n")

