"""Test script to demonstrate the system capabilities"""

from orchestrator import ResearchAssistantOrchestrator
import json


def test_query(query: str):
    """Test a single query"""
    print(f"\n{'='*80}")
    print(f"TESTING QUERY: {query}")
    print(f"{'='*80}")
    
    orchestrator = ResearchAssistantOrchestrator()
    result = orchestrator.process_query(query)
    
    print("\n" + "="*80)
    print("RESULT")
    print("="*80)
    print(f"\nQuery: {result['query']}")
    print(f"\nAnswer:\n{result['answer']}")
    print(f"\nMetadata:")
    print(f"  - Completeness Score: {result['metadata'].get('completeness_score', 0):.2f}")
    print(f"  - Is Complete: {result['metadata'].get('is_complete', False)}")
    print(f"  - Sources: {len(result['sources'])}")
    print(f"  - Validation Passed: {result['metadata'].get('validation_passed', False)}")
    
    if result.get('gaps'):
        print(f"\nGaps Identified: {len(result['gaps'])}")
        for gap in result['gaps']:
            print(f"  - {gap.get('subtask', 'Unknown')}: {gap.get('issue', '')}")
    
    print("\n" + "="*80)
    print("MESSAGE FLOW SUMMARY")
    print("="*80)
    for msg in result['message_flow']:
        print(f"{msg['from']} → {msg['to']}: {msg['type']}")
    
    return result


if __name__ == "__main__":
    # Test different types of queries
    test_queries = [
        "What is machine learning?",
        "How do neural networks work?",
        "Compare Python and JavaScript"
    ]
    
    print("\n" + "="*80)
    print("5-AGENT AI RESEARCH ASSISTANT - SYSTEM TEST")
    print("="*80)
    
    results = []
    for query in test_queries:
        result = test_query(query)
        results.append(result)
        print("\n" + "-"*80 + "\n")
    
    print("\n" + "="*80)
    print("ALL TESTS COMPLETED")
    print("="*80)
    print(f"\nTotal queries processed: {len(results)}")
    print(f"Average completeness: {sum(r['metadata'].get('completeness_score', 0) for r in results) / len(results):.2f}")

