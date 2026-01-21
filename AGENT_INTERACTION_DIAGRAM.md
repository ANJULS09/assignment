# Agent Interaction Diagram

## Overview Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    AI RESEARCH ASSISTANT SYSTEM                      │
└─────────────────────────────────────────────────────────────────────┘

                            User Query
                                │
                                ▼
        ┌───────────────────────────────────────────────┐
        │            USER AGENT                         │
        │  • Accepts user query                        │
        │  • Validates input                           │
        │  • Formats for processing                    │
        └───────────────────┬───────────────────────────┘
                            │
                    [message: query]
                            │
                            ▼
        ┌───────────────────────────────────────────────┐
        │          PLANNER AGENT                        │
        │  • Analyzes query structure                  │
        │  • Breaks into subtasks                      │
        │  • Prioritizes research areas                │
        └───────────────────┬───────────────────────────┘
                            │
                    [message: plan]
                            │
                            ▼
        ┌───────────────────────────────────────────────┐
        │          RESEARCH AGENT                       │
        │  • Conducts research on subtasks             │
        │  • Gathers information                       │
        │  • Collects sources                          │
        └───────────────────┬───────────────────────────┘
                            │
                    [message: research]
                            │
                            ▼
        ┌───────────────────────────────────────────────┐
        │         VALIDATOR AGENT                       │
        │  • Validates research quality                │
        │  • Checks relevance                          │
        │  • Identifies gaps                           │
        └───────────────────┬───────────────────────────┘
                            │
                    [message: validation]
                            │
                            ▼
        ┌───────────────────────────────────────────────┐
        │         SUMMARIZER AGENT                      │
        │  • Synthesizes findings                      │
        │  • Creates final answer                      │
        │  • Includes metadata                         │
        └───────────────────┬───────────────────────────┘
                            │
                    [message: summary]
                            │
                            ▼
                        Final Answer
                         to User
```

## Detailed Sequence Diagram

```
User          User Agent       Planner        Research       Validator      Summarizer
  │              │                │              │               │               │
  │──Query──────>│                │              │               │               │
  │              │                │              │               │               │
  │              │──query────────>│              │               │               │
  │              │                │              │               │               │
  │              │                │─Planning────│               │               │
  │              │                │              │               │               │
  │              │                │──plan───────>│               │               │
  │              │                │              │               │               │
  │              │                │              │─Researching───│               │
  │              │                │              │               │               │
  │              │                │              │──research────>│               │
  │              │                │              │               │               │
  │              │                │              │               │─Validating────│
  │              │                │              │               │               │
  │              │                │              │               │─validation───>│
  │              │                │              │               │               │
  │              │                │              │               │               │─Synthesizing
  │              │                │              │               │               │
  │              │                │              │               │               │──summary──>│
  │              │                │              │               │               │            │
  │<─────────────────────────────────────────────────────────────────────────────│
  │                               Final Answer                                   │
```

## Message Flow with Data

```
┌──────────────┐
│ Query: "What │
│ is ML?"      │
└──────┬───────┘
       │
       ▼
  ┌─────────┐
  │  query  │ {query: "What is ML?", user_id: "user1"}
  └────┬────┘
       │
       ▼
  ┌─────────┐
  │  plan   │ {
  └────┬────┘   subtasks: [
       │          {task: "Define ML", type: "definition"},
       │          {task: "Find characteristics", type: "characteristics"}
       │        ]
       │      }
       ▼
  ┌─────────┐
  │research │ {
  └────┬────┘   research_results: [
       │          {findings: "...", sources: [...], confidence: 0.85},
       │          {findings: "...", sources: [...], confidence: 0.90}
       │        ]
       │      }
       ▼
  ┌─────────────┐
  │ validation  │ {
  └──────┬──────┘   validation_results: [...],
       │          gaps: [],
       │          is_complete: true,
       │          completeness_score: 0.92
       │        }
       ▼
  ┌─────────┐
  │ summary │ {
  └────┬────┘   answer: "Based on research, ML is...",
       │        metadata: {completeness_score: 0.92},
       │        sources: [...]
       │      }
       ▼
   Final Answer
```

## Agent Communication Matrix

| From → To      | User | Planner | Research | Validator | Summarizer |
|----------------|------|---------|----------|-----------|------------|
| **User**       | -    | query   | -        | -         | -          |
| **Planner**    | -    | -       | plan     | -         | -          |
| **Research**   | -    | -       | -        | research  | -          |
| **Validator**  | -    | -       | -        | -         | validation |
| **Summarizer** | summary | - | -        | -         | -          |

**Error Handling**: Any agent can send error messages to the next agent in the chain, which propagates to the user.

## State Transitions

```
QUERY RECEIVED
     │
     ▼
PLANNING
     │
     ▼
RESEARCHING
     │
     ▼
VALIDATING
     │
     ▼
SUMMARIZING
     │
     ▼
ANSWER READY
```

## Message Types

| Type        | Sender     | Receiver  | Purpose                          |
|-------------|------------|-----------|----------------------------------|
| query       | User       | Planner   | Initial user query               |
| plan        | Planner    | Research  | Research plan with subtasks      |
| research    | Research   | Validator | Research results                 |
| validation  | Validator  | Summarizer| Validated results + gaps         |
| summary     | Summarizer | User      | Final synthesized answer         |
| error       | Any        | Next/User | Error notification               |

## Data Flow

```
Query String
     │
     ▼
User Agent Processing
     │
     ▼
Query Dictionary (JSON)
     │
     ▼
Planner Processing
     │
     ▼
Subtask List (JSON)
     │
     ▼
Research Processing
     │
     ▼
Research Results Array (JSON)
     │
     ▼
Validation Results (JSON)
     │
     ▼
Final Answer + Metadata (JSON)
```

## Error Propagation

```
Any Agent Error
     │
     ▼
Error Message Created
     │
     ▼
Sent to Next Agent
     │
     ▼
Propagates Through Chain
     │
     ▼
Reaches Summarizer or User
     │
     ▼
Error Included in Final Response
```

## Key Interactions

1. **User → Planner**: Query initiation and validation
2. **Planner → Research**: Task decomposition and prioritization
3. **Research → Validator**: Raw findings submission
4. **Validator → Summarizer**: Quality-checked results with gap analysis
5. **Summarizer → User**: Final synthesized answer with metadata

Each interaction is:
- **Asynchronous**: Messages can be queued
- **Traceable**: All messages have timestamps and IDs
- **Reversible**: History allows reconstruction
- **Extensible**: New message types can be added

