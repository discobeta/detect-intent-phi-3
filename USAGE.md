# Usage Guide

## Quick Start

1. **Install and Setup**
   ```bash
   ./setup.sh
   ```

2. **Activate Virtual Environment**
   ```bash
   source venv/bin/activate
   ```

3. **Run the Agent**
   ```bash
   python -m src.cli.main
   # or
   ./run_agent.py
   ```

## Example Conversations

### Creating a Client

```
You: I want to create a new client
Agent: I'll help you create client. I'll need some information.
       What's the client's full name?

You: John Smith
Agent: What's their email address?

You: john.smith@example.com
Agent: What's their phone number?

You: 555-123-4567
Agent: What company do they work for?

You: Acme Corp
Agent: Great! I have all the information:
       - Name: John Smith
       - Email: john.smith@example.com
       - Phone: 555-123-4567
       - Company: Acme Corp
       
       Shall I proceed with this action? (yes/no)

You: yes
Agent: ✅ Client created successfully with ID: CLI_A1B2C3D4
```

### Creating a Project

```
You: Create a new project
Agent: I'll help you create project. What's the project name?

You: Website Redesign
Agent: Which client is this project for? (provide client ID)

You: CLI_A1B2C3D4
Agent: Please provide a brief description of the project.

You: Complete website overhaul with modern design
Agent: What's the project budget?

You: $50000
Agent: Great! I have all the information:
       - Name: Website Redesign
       - Client Id: CLI_A1B2C3D4
       - Description: Complete website overhaul with modern design
       - Budget: 50000.0
       
       Shall I proceed? (yes/no)

You: yes
Agent: ✅ Project created successfully with ID: PRJ_X1Y2Z3W4
```

### Searching for Information

```
You: Show me all clients from Acme Corp
Agent: Found 2 client(s)

📋 Client Details:
• ID: CLI_A1B2C3D4
  Name: John Smith
  Email: john.smith@example.com
  Phone: 555-123-4567
  Company: Acme Corp

• ID: CLI_E5F6G7H8
  Name: Jane Doe
  Email: jane.doe@example.com
  Phone: 555-5678
  Company: Acme Corp
```

### Updating Information

```
You: I need to update a client
Agent: Which client would you like to update? (provide client ID)

You: CLI_A1B2C3D4
Agent: Which field would you like to update? (name, email, phone, or company)

You: email
Agent: What's the new value?

You: john.smith@newcompany.com
Agent: Shall I proceed? (yes/no)

You: yes
Agent: ✅ Client CLI_A1B2C3D4 updated successfully
```

## Commands

- **help** - Show available commands and capabilities
- **cancel** - Cancel current operation
- **exit/quit** - Exit the application

## Tips

1. **Natural Language**: Speak naturally - the agent understands variations like:
   - "I want to create a new client"
   - "Add a client"
   - "New client please"
   - "Can you help me register a client?"

2. **Corrections**: If you make a mistake, you can say "cancel" and start over

3. **Client IDs**: When asked for a client ID, use the format CLI_XXXXXXXX

4. **Project IDs**: When asked for a project ID, use the format PRJ_XXXXXXXX

5. **Confirmations**: Always confirm with "yes" or "no" when asked

## Troubleshooting

### Agent Not Responding
- Check if Ollama is running: `ollama list`
- Restart Ollama: `ollama serve`

### Slow Responses
- This is normal for first responses as the model loads
- Subsequent responses should be faster

### Model Not Found
- Pull the model: `ollama pull phi3:mini`

### Database Errors
- Check the data directory exists
- Delete `data/agent.db` to reset the database