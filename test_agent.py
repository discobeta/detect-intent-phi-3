#!/usr/bin/env python3
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent


async def test_agent():
    agent = ConversationalAgent()
    
    try:
        print("Initializing agent...")
        await agent.initialize()
        print("Agent initialized successfully!\n")
        
        # Test creating a client
        test_messages = [
            "I want to create a new client",
            "John Smith", 
            "john.smith@example.com",
            "555-123-4567",
            "Acme Corporation"
        ]
        
        print("=== Testing Client Creation ===")
        for message in test_messages:
            print(f"\nUser: {message}")
            response = await agent.process_message(message)
            print(f"Agent: {response}")
        
        # Test searching for clients  
        print("\n\n=== Testing Client Search ===")
        search_message = "Show me all clients"
        print(f"\nUser: {search_message}")
        response = await agent.process_message(search_message)
        print(f"Agent: {response}")
        
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(test_agent())