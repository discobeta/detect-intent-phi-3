# Claude Code Prompt: Build Local Intent Detection & Slot Filling Agent for macOS

I need you to build a complete local conversational agent system on macOS that can:

1. **Detect user intents** from natural language (especially CRUD operations like “create new client”)
1. **Extract entities** from user input (names, emails, phone numbers, etc.)
1. **Manage conversation state** to collect required information through slot filling
1. **Prompt for missing fields** intelligently while retaining collected data
1. **Execute functions** once all required data is gathered

## System Requirements

- **Platform**: macOS with Apple Silicon or Intel
- **Hardware**: 48GB RAM (optimize for this setup)
- **Local LLM**: Use Ollama with Phi-3-mini
- **Framework**: Python-based solution
- **No external APIs**: Everything must run locally

## Core Functionality Needed

### Intent Detection Categories

```
- CREATE_CLIENT (requires: name, email, phone, company)
- UPDATE_CLIENT (requires: client_id, field_to_update, new_value)
- DELETE_CLIENT (requires: client_id, confirmation)
- GET_CLIENT (requires: search_criteria)
- CREATE_PROJECT (requires: name, client_id, description, budget)
- UPDATE_PROJECT (requires: project_id, field_to_update, new_value)
```

### Entity Types to Extract

```
- PERSON_NAME (first_name, last_name)
- EMAIL_ADDRESS
- PHONE_NUMBER
- COMPANY_NAME
- MONETARY_AMOUNT
- DATE_TIME
- PROJECT_NAME
- CLIENT_ID
- PROJECT_ID
```

### Required Field Definitions

```javascript
const REQUIRED_FIELDS = {
  CREATE_CLIENT: ['name', 'email', 'phone', 'company'],
  CREATE_PROJECT: ['name', 'client_id', 'description', 'budget'],
  UPDATE_CLIENT: ['client_id', 'field', 'value'],
  // ... etc
}
```

## Example Conversation Flow

```
User: "I would like to create a new client"
Agent: "I'll help you create a new client. I'll need their name, email, phone number, and company. Let's start - what's their name?"

User: "His name is David Rodriguez"
Agent: "Got it - David Rodriguez. What's his email address?"

User: "david.rodriguez@techcorp.com"
Agent: "Perfect. And what's his phone number?"

User: "555-123-4567"
Agent: "Great. Finally, what company does David work for?"

User: "TechCorp Solutions"
Agent: "Excellent! I have all the information:
- Name: David Rodriguez
- Email: david.rodriguez@techcorp.com  
- Phone: 555-123-4567
- Company: TechCorp Solutions

Creating the client now... ✅ Client created successfully with ID: CLI_001"
```

## Technical Architecture Required

### 1. Ollama Integration

- Set up Ollama with appropriate model (Phi-3-mini recommended)
- Create prompt templates for intent classification
- Build entity extraction prompts
- Implement conversation context management

### 2. Conversation State Manager

```javascript
class ConversationState {
  currentIntent: string
  collectedData: object
  missingFields: string[]
  conversationHistory: object[]
  
  updateSlot(field, value)
  getMissingFields()
  isComplete()
  generateNextPrompt()
}
```

### 3. Intent Classification System

- Design prompts that reliably classify user intents
- Handle ambiguous cases and ask for clarification
- Provide confidence scores for classification
- Support for compound intents

### 4. Entity Extraction Engine

- Extract multiple entity types from single utterances
- Handle variations in how users express information
- Validate extracted entities (email format, phone format, etc.)
- Resolve conflicts and ask for clarification

### 5. Slot Filling Dialog Manager

- Track which fields are collected vs missing
- Generate contextual prompts for missing information
- Handle corrections and updates to previously collected data
- Maintain conversation flow naturally

### 6. Function Execution System

- Database operations (SQLite or similar lightweight option)
- CRUD operations for clients, projects, etc.
- Success/error handling and user feedback
- Data validation before execution

## Implementation Details Needed

### Project Structure

```
local-intent-agent/
├── src/
│   ├── models/           # Ollama integration
│   ├── intent/           # Intent detection logic
│   ├── entities/         # Entity extraction
│   ├── dialogue/         # Conversation management
│   ├── functions/        # Business logic functions
│   ├── database/         # Local data storage
│   └── cli/              # Command line interface
├── prompts/              # LLM prompt templates
├── config/               # Configuration files
├── tests/                # Unit and integration tests
└── README.md
```

### Key Components to Build

1. **Ollama Client**: Connect to local Ollama instance
1. **Intent Classifier**: Prompt-based classification with confidence scoring
1. **Entity Extractor**: NER using structured prompts
1. **Dialogue Manager**: State machine for conversation flow
1. **Slot Validator**: Data validation and formatting
1. **Function Router**: Execute appropriate business logic
1. **CLI Interface**: Interactive command-line chat interface

### Installation & Setup Requirements

- Install Ollama on macOS
- Download and configure Phi-3-mini model
- Set up Python environment
- Initialize local database (SQLite)
- Configure prompt templates
- Create CLI interface for testing

### Performance Optimization

- Implement prompt caching for repeated classifications
- Use streaming responses for better UX
- Optimize model parameters for speed vs accuracy
- Add conversation timeouts and state cleanup

### Testing & Validation

- Unit tests for each component
- Integration tests for full conversation flows
- Performance benchmarks for response times
- Accuracy testing with sample conversations

## Specific Technical Constraints

- **Memory Management**: Optimize for 48GB RAM usage
- **Response Time**: Target under 2 seconds per response
- **Accuracy**: 90%+ intent classification accuracy
- **Local Only**: No external API dependencies
- **Cross-Platform**: Works on both Intel and Apple Silicon Macs

## Advanced Features to Include

- **Multi-turn conversation support** with context retention
- **Conversation branching** when users change topics mid-flow
- **Undo/correction capabilities** for misunderstood inputs
- **Batch processing** for multiple operations
- **Conversation logging** and replay functionality
- **Model swapping** capability for different use cases

Please build this as a complete, production-ready system with proper error handling, logging, and documentation. Include setup scripts, example configurations, and a comprehensive README for deployment.
