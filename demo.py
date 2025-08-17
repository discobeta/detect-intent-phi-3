#!/usr/bin/env python3
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent


async def demo():
    agent = ConversationalAgent()
    
    try:
        print("🚀 Initializing Local Intent Detection Agent...")
        await agent.initialize()
        print("✅ Agent initialized successfully!\n")
        
        # Demo 1: Create a client
        print("=" * 60)
        print("DEMO 1: Creating a New Client")
        print("=" * 60)
        
        client_messages = [
            "I want to create a new client",
            "David Rodriguez", 
            "david.rodriguez@techcorp.com",
            "555-123-4567",
            "TechCorp Solutions",
            "yes"  # Confirmation
        ]
        
        for message in client_messages:
            print(f"\n👤 User: {message}")
            response = await agent.process_message(message)
            print(f"🤖 Agent: {response}")
        
        # Demo 2: Search for clients
        print("\n\n" + "=" * 60)
        print("DEMO 2: Searching for Clients")
        print("=" * 60)
        
        agent.conversation_id = None  # Reset conversation
        
        search_message = "Show me all clients from TechCorp"
        print(f"\n👤 User: {search_message}")
        response = await agent.process_message(search_message)
        print(f"🤖 Agent: {response}")
        
        # Demo 3: Create a project
        print("\n\n" + "=" * 60)
        print("DEMO 3: Creating a New Project")
        print("=" * 60)
        
        agent.conversation_id = None  # Reset conversation
        
        project_messages = [
            "I need to create a new project",
            "Website Redesign",
            "CLI_", # Will need to get the actual client ID from above
            "Complete redesign of the company website with modern UI/UX",
            "50000",
            "yes"
        ]
        
        # First get the client ID
        print(f"\n👤 User: {project_messages[0]}")
        response = await agent.process_message(project_messages[0])
        print(f"🤖 Agent: {response}")
        
        print(f"\n👤 User: {project_messages[1]}")
        response = await agent.process_message(project_messages[1])
        print(f"🤖 Agent: {response}")
        
        # Use a placeholder client ID for demo
        print(f"\n👤 User: CLI_12345678")
        response = await agent.process_message("CLI_12345678")
        print(f"🤖 Agent: {response}")
        
        for message in project_messages[3:]:
            print(f"\n👤 User: {message}")
            response = await agent.process_message(message)
            print(f"🤖 Agent: {response}")
        
        # Demo 4: Help and cancel
        print("\n\n" + "=" * 60)
        print("DEMO 4: Help and Cancel Commands")
        print("=" * 60)
        
        agent.conversation_id = None  # Reset conversation
        
        print(f"\n👤 User: help")
        response = await agent.process_message("help")
        print(f"🤖 Agent: {response}")
        
        print(f"\n👤 User: I want to update a client")
        response = await agent.process_message("I want to update a client")
        print(f"🤖 Agent: {response}")
        
        print(f"\n👤 User: cancel")
        response = await agent.process_message("cancel")
        print(f"🤖 Agent: {response}")
        
        print("\n\n✅ Demo completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during demo: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await agent.cleanup()
        print("\n👋 Agent cleaned up and shut down.")


if __name__ == "__main__":
    asyncio.run(demo())