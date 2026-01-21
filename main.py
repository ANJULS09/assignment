"""Main entry point for the AI Research Assistant"""

from orchestrator import ResearchAssistantOrchestrator
import sys


def main():
    """Main function to run the research assistant"""
    orchestrator = ResearchAssistantOrchestrator()
    
    # Example queries to demonstrate the system
    example_queries = [
        "What is machine learning and how does it work?",
        "Explain how transformers work in natural language processing",
        "What are the key differences between Python and JavaScript?"
    ]
    
    if len(sys.argv) > 1:
        # Use command-line argument as query
        query = " ".join(sys.argv[1:])
        result = orchestrator.process_query(query)
        
        print("\n" + "="*80)
        print("FINAL ANSWER")
        print("="*80)
        print(result["answer"])
        print("\n" + "="*80)
        print("METADATA")
        print("="*80)
        print(f"Completeness Score: {result['metadata'].get('completeness_score', 0):.2f}")
        print(f"Is Complete: {result['metadata'].get('is_complete', False)}")
        print(f"Sources: {len(result['sources'])}")
        print("="*80 + "\n")
        
        # Print message flow
        orchestrator.print_message_flow()
        
    else:
        # Run example queries
        print("\n" + "="*80)
        print("AI RESEARCH ASSISTANT - DEMONSTRATION")
        print("="*80)
        print("\nRunning example queries...\n")
        
        for i, query in enumerate(example_queries, 1):
            print(f"\n{'#'*80}")
            print(f"EXAMPLE {i}/{len(example_queries)}")
            print(f"{'#'*80}\n")
            
            result = orchestrator.process_query(query)
            
            print("\n" + "="*80)
            print("FINAL ANSWER")
            print("="*80)
            print(result["answer"])
            print("\n" + "="*80)
            
            if i < len(example_queries):
                input("\nPress Enter to continue to next example...")
                orchestrator = ResearchAssistantOrchestrator()  # Reset for next query


if __name__ == "__main__":
    main()

