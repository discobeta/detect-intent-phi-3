# Local Intent Detection & Slot Filling Agent

A production-ready conversational agent system for macOS that performs intent detection, entity extraction, and slot filling entirely locally using Ollama and Phi-3-mini.

## Features

- **Local LLM Integration**: Uses Ollama with Phi-3-mini for all AI operations
- **Intent Detection**: Classifies user intents for CRUD operations
- **Entity Extraction**: Extracts names, emails, phone numbers, companies, etc.
- **Slot Filling**: Intelligently collects required information through conversation
- **State Management**: Maintains conversation context and handles multi-turn dialogues
- **SQLite Database**: Local storage for clients and projects
- **Rich CLI**: Beautiful command-line interface with formatted output

## Requirements

- macOS (Intel or Apple Silicon)
- Python 3.8+
- Ollama installed and running
- 48GB RAM recommended for optimal performance

## Installation

### 1. Install Ollama

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama service
ollama serve

# Pull the Phi-3-mini model
ollama pull phi3:mini
```

### 2. Clone and Setup Project

```bash
# Clone the repository
git clone <repository-url>
cd local-intent-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env
```

### 3. Install as Package (Optional)

```bash
# Install in development mode
pip install -e .
```

## Usage

### Running the Agent

```bash
# Using Python directly
python -m src.cli.main

# Or if installed as package
intent-agent

# With options
intent-agent --debug --model phi3:mini --host http://localhost:11434
```

### Example Conversations

#### Creating a Client
```
You: I want to create a new client
Agent: I'll help you create a new client. I'll need some information.

What's the client's full name?
You: John Smith
Agent: Got it - John Smith. What's their email address?
You: john.smith@example.com
Agent: Perfect. And what's their phone number?
You: 555-1234
Agent: Great. Finally, what company do they work for?
You: Acme Corp
Agent: Excellent! I have all the information:
- Name: John Smith
- Email: john.smith@example.com
- Phone: 555-1234
- Company: Acme Corp

Shall I proceed with this action? (yes/no)
You: yes
Agent: ✅ Client created successfully with ID: CLI_A1B2C3D4
```

#### Searching for Clients
```
You: Show me all clients from Acme Corp
Agent: Found 2 client(s)

📋 Client Details:

• ID: CLI_A1B2C3D4
  Name: John Smith
  Email: john.smith@example.com
  Phone: 555-1234
  Company: Acme Corp

• ID: CLI_E5F6G7H8
  Name: Jane Doe
  Email: jane.doe@example.com
  Phone: 555-5678
  Company: Acme Corp
```

## Architecture

### Core Components

1. **Ollama Client** (`src/models/ollama_client.py`)
   - Manages connection to local Ollama instance
   - Handles model loading and inference
   - Supports both streaming and batch generation

2. **Intent Classifier** (`src/intent/intent_classifier.py`)
   - Classifies user input into predefined intents
   - Provides confidence scores
   - Handles context from conversation history

3. **Entity Extractor** (`src/entities/entity_extractor.py`)
   - Combines LLM-based and regex-based extraction
   - Validates extracted entities
   - Normalizes values (e.g., phone numbers)

4. **Conversation State Manager** (`src/dialogue/conversation_state.py`)
   - Tracks conversation state and collected slots
   - Manages required fields for each intent
   - Handles conversation timeouts

5. **Dialogue Manager** (`src/dialogue/dialogue_manager.py`)
   - Orchestrates the conversation flow
   - Generates contextual prompts
   - Handles confirmations and cancellations

6. **Function Executor** (`src/functions/function_executor.py`)
   - Executes business logic after slot collection
   - Validates data before execution
   - Handles errors gracefully

7. **Database Manager** (`src/database/db_manager.py`)
   - Async SQLite operations
   - CRUD operations for clients and projects
   - Conversation logging

## Configuration

Edit `.env` file to customize:

```env
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=phi3:mini
DATABASE_PATH=./data/agent.db
LOG_LEVEL=INFO
CONVERSATION_TIMEOUT=300
MAX_RETRIES=3
```

## Performance Optimization

- **Prompt Caching**: Reuses classification prompts for efficiency
- **Streaming Responses**: Better UX with progressive output
- **Async Operations**: Non-blocking database and LLM operations
- **Memory Management**: Optimized for 48GB RAM systems

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_intent_classifier.py
```

### Project Structure

```
local-intent-agent/
├── src/
│   ├── models/           # Ollama integration
│   ├── intent/           # Intent detection
│   ├── entities/         # Entity extraction
│   ├── dialogue/         # Conversation management
│   ├── functions/        # Business logic
│   ├── database/         # Data persistence
│   └── cli/              # CLI interface
├── prompts/              # LLM prompt templates
├── config/               # Configuration files
├── tests/                # Test suite
├── data/                 # SQLite database
└── README.md
```

## Troubleshooting

### Common Issues

1. **Ollama Connection Error**
   - Ensure Ollama is running: `ollama serve`
   - Check the host URL in `.env`

2. **Model Not Found**
   - Pull the model: `ollama pull phi3:mini`
   - Verify with: `ollama list`

3. **Slow Response Times**
   - Check available RAM
   - Consider using a smaller model
   - Adjust `OLLAMA_MAX_TOKENS` in `.env`

## License

MIT License - See LICENSE file for details