#!/usr/bin/env python3
"""
Quick test of various natural language inputs
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent


async def quick_test():
    agent = ConversationalAgent()
    
    try:
        print("🚀 Quick Natural Language Test...")
        await agent.initialize()
        print("✅ Agent ready!\n")
        
        # Test various natural language patterns
        test_inputs = [
            # From test_input.md - various styles
            "Create a new client",
            "I have a new client to add",
            "Got a new client that needs to be in the system",
            "Add John Smith as a new client",
            "We just closed a deal with a new client",
            "Urgent: need to add new client ASAP",
            "How do I add a new client?",
            "I need to add someone",
            "New client intake for law firm",
            "Add enterprise client",
            "Begin client creation process",
            "Excited to add our new client!",
            "When ready, create new client",
            "Add new local client",
            "Client data entry required",
            
            # Natural speech with hesitations
            "uhh so I need to create a new client",
            "um yeah I gotta add a client real quick",
            "so like we have this new customer to register",
            
            # With corrections
            "create client for John, no wait, James Smith",
            "add new client Sarah Williams, actually Sarah Wilson",
            
            # Complete info
            "add client David Chen email d.chen@tech.com phone 212-555-1234 company TechCorp address 123 Main St NYC",
            
            # Vague but should still work
            "someone new",
            "need to register someone",
            "new person for the system",
        ]
        
        success_count = 0
        
        for i, test_input in enumerate(test_inputs, 1):
            print(f"\n{i}. Testing: \"{test_input}\"")
            agent.conversation_id = None  # Reset for each test
            
            try:
                response = await agent.process_message(test_input)
                
                # Check if response indicates successful intent detection
                if any(phrase in response.lower() for phrase in [
                    "i'll help you create", 
                    "what's", 
                    "full name",
                    "i have all the information",
                    "shall i proceed"
                ]):
                    print(f"   ✅ Success: {response[:80]}...")
                    success_count += 1
                else:
                    print(f"   ❓ Response: {response[:80]}...")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
        
        print(f"\n{'='*60}")
        print(f"SUMMARY: {success_count}/{len(test_inputs)} inputs handled correctly")
        print(f"Success Rate: {success_count/len(test_inputs)*100:.1f}%")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(quick_test())