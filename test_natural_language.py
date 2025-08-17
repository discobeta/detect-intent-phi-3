#!/usr/bin/env python3
"""
Test script that simulates natural language voice commands with hesitations,
corrections, and various speech patterns that users might use.
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent


async def test_natural_language():
    agent = ConversationalAgent()
    
    try:
        print("🚀 Initializing Natural Language Test Agent...")
        await agent.initialize()
        print("✅ Agent initialized successfully!\n")
        
        # Test scenarios with natural language
        test_scenarios = [
            {
                "name": "Complete info in one message with hesitations",
                "messages": [
                    "uhh I need to create a new client, his name is, ehh, Michael Johnson, no wait, Michael Johnston with a T, email is m.johnston@techcorp.com, phone is uhm 917-555-0123, and he works at, let me think, TechCorp Industries, address is 123 Park Ave, Suite 1500, New York NY 10017",
                    "yes"
                ]
            },
            {
                "name": "Natural speech with corrections",
                "messages": [
                    "so I want to add a new client to the system",
                    "her name is Sarah, uhh, Sarah Williams... actually Sarah Wilson",
                    "sarah.wilson@designstudio.com", 
                    "hmm the phone number is 646-555... wait let me check... 646-555-9876",
                    "she works at Creative Design Studio",
                    "the address is uhh 456 Broadway, Floor 8, New York, NY 10013",
                    "yes please"
                ]
            },
            {
                "name": "Conversational with interruptions",
                "messages": [
                    "hey can you help me create a new client?",
                    "okay so his name is David Chen",
                    "d.chen@startupinc.com",
                    "oh the phone? it's 212-555-3456",
                    "he's with Startup Inc",
                    "hmm address... let me see... 789 Madison Avenue, New York, NY 10065",
                    "yeah confirm"
                ]
            },
            {
                "name": "Informal with filler words",
                "messages": [
                    "um yeah I gotta add a client real quick",
                    "so like her name is Jessica Martinez",
                    "jmartinez@lawfirm.com",
                    "uh phone is like 718-555-2222 I think",
                    "oh right the company, it's Martinez & Associates Law Firm",
                    "address? oh yeah 321 Court Street, Brooklyn, NY 11201",
                    "yep"
                ]
            },
            {
                "name": "Voice command style with all info",
                "messages": [
                    "create new client Robert Thompson email r.thompson@finance.com phone 917-555-8888 company Thompson Financial Services address 555 Wall Street New York NY 10005",
                    "y"
                ]
            },
            {
                "name": "Uncertain responses",
                "messages": [
                    "I need to create a client but I don't have all the info",
                    "the name is James Anderson",
                    "james.anderson@email.com... I think that's right",
                    "uhh I'm not sure about the phone... maybe 555-1234?",
                    "I don't really know the company name",
                    "hmm no specific address either",
                    "yes go ahead"
                ]
            },
            {
                "name": "Multiple pieces of info with corrections",
                "messages": [
                    "add client Lisa Chang, wait that's Lisa Zhang with a Z, email lzhang@techstartup.io phone is 415... no sorry that's 212-555-7777",
                    "Tech Innovations LLC",
                    "100 Innovation Way, Suite 200, New York, NY 10001",
                    "yes"
                ]
            },
            {
                "name": "Casual conversation flow",
                "messages": [
                    "hey so I just met this new client and need to add them",
                    "yeah his name is Carlos Rodriguez", 
                    "carlos.r@marketing.agency",
                    "let me find his card... okay phone is 646-555-3333",
                    "he runs Rodriguez Marketing Agency",
                    "their office is at uhh 200 Fifth Avenue, 10th Floor, New York, NY 10010",
                    "yup that's correct"
                ]
            }
        ]
        
        for i, scenario in enumerate(test_scenarios):
            print(f"\n{'='*60}")
            print(f"TEST {i+1}: {scenario['name']}")
            print(f"{'='*60}")
            
            # Reset conversation for each scenario
            agent.conversation_id = None
            
            for message in scenario['messages']:
                print(f"\n👤 User: {message}")
                response = await agent.process_message(message)
                print(f"🤖 Agent: {response}")
                
                # Small delay to simulate conversation flow
                await asyncio.sleep(0.5)
            
            print(f"\n✅ Completed: {scenario['name']}")
            
            # Longer delay between scenarios
            await asyncio.sleep(1)
        
        # Test some error scenarios
        print(f"\n\n{'='*60}")
        print("ERROR HANDLING TESTS")
        print(f"{'='*60}")
        
        error_scenarios = [
            {
                "name": "Gibberish input",
                "messages": [
                    "asdfgh jklqwerty create blah blah",
                    "what?"
                ]
            },
            {
                "name": "Conflicting information",
                "messages": [
                    "create a client named John Smith but his name is also Bob Johnson",
                    "john@smith.com but also bob@johnson.com",
                    "uhh I don't know"
                ]
            }
        ]
        
        for scenario in error_scenarios:
            print(f"\n--- {scenario['name']} ---")
            agent.conversation_id = None
            
            for message in scenario['messages']:
                print(f"\n👤 User: {message}")
                response = await agent.process_message(message)
                print(f"🤖 Agent: {response}")
        
        print("\n\n✅ All natural language tests completed!")
        
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await agent.cleanup()
        print("\n👋 Test agent cleaned up.")


if __name__ == "__main__":
    asyncio.run(test_natural_language())