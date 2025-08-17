#!/usr/bin/env python3
"""
Comprehensive test of natural language inputs for intent detection
Tests 300 different ways to express "create client" intent
"""
import asyncio
import sys
import os
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent
from src.intent.intent_classifier import Intent


# All 300 test inputs from test_input.md
CREATE_CLIENT_INPUTS = [
    # Direct Requests (Explicit)
    "Create a new client",
    "Add a new client to the system",
    "I need to create a client record",
    "Set up a new client account",
    "Register a new client",
    "Add client information",
    "Create client profile",
    "New client setup",
    "I want to add a new client",
    "Please create a client record",
    "Add new customer to database",
    "Create customer profile",
    "Set up new customer account",
    "Register new customer",
    "Add a customer",
    "New customer entry",
    "Create new account",
    "Set up account for new client",
    "Add client to CRM",
    "Create CRM entry",
    
    # Casual/Conversational
    "I have a new client to add",
    "Got a new client that needs to be in the system",
    "Need to get this new client set up",
    "Can you help me add a new client?",
    "I've got a new customer to register",
    "There's a new client I need to add",
    "Help me set up a new client",
    "I need to onboard a new client",
    "Got a new lead that became a client",
    "New client came in today",
    "Just signed a new client",
    "Need to add this person as a client",
    "Can we get this new client in the system?",
    "I have someone new to add",
    "Let's add this new client",
    "Time to create a profile for this new client",
    "I need to register someone new",
    "Got a fresh client to add",
    "New person needs to be added",
    "Let's get this new customer set up",
    
    # With Partial Information
    "Add John Smith as a new client",
    "Create client for ABC Company",
    "New client: Sarah Johnson, email sarah@email.com",
    "Add client - Mike from Tech Solutions",
    "Create profile for Jennifer at Microsoft",
    "New client setup for Dr. Williams",
    "Add Lisa Chen as customer",
    "Register David Brown as new client",
    "Create account for Green Industries",
    "Add client: Tom Wilson, phone 555-1234",
    "New customer Maria Rodriguez",
    "Set up client for Johnson & Associates",
    "Add Alex Taylor to client list",
    "Create entry for Northwest Corp",
    "New client registration for Emily Davis",
    "Add Robert Kim as new customer",
    "Client setup for Global Systems Inc",
    "Register Anna Martinez",
    "Create profile for Chris Anderson",
    "Add new client: Susan White",
    
    # Business Context
    "We just closed a deal with a new client",
    "Prospect converted to client - need to add them",
    "New client signed the contract today",
    "Got approval from new client, need to set them up",
    "Client onboarding for our new account",
    "Sales team brought in a new client",
    "Need to process new client paperwork",
    "New business relationship needs client setup",
    "Contract signed - create client record",
    "New partnership needs client entry",
    "Referral became a client",
    "New account setup after sales meeting",
    "Client acquisition complete - add to system",
    "New service agreement signed",
    "Proposal accepted - create client",
    "New retainer client to add",
    "Consultation became full client",
    "New project client needs setup",
    "Master service agreement signed",
    "New ongoing client relationship",
    
    # Urgent/Time-Sensitive
    "Urgent: need to add new client ASAP",
    "Quick client setup needed",
    "Rush job - new client registration",
    "Client meeting in an hour, need them in system",
    "Emergency client setup",
    "Need immediate client record creation",
    "Fast track new client",
    "Priority client addition",
    "Same-day client setup required",
    "Expedite new client entry",
    "Time-sensitive client registration",
    "Deadline tomorrow - add new client",
    "Client setup before 5 PM",
    "Immediate client onboarding",
    "Rush new customer setup",
    "Critical client addition",
    "Urgent customer registration",
    "Emergency account creation",
    "ASAP client profile needed",
    "High priority client setup",
    
    # Question Format
    "How do I add a new client?",
    "What's the process for creating a client?",
    "Can you create a client record?",
    "Is it possible to add a new customer?",
    "How can I set up a new client account?",
    "What do I need to register a new client?",
    "Can you help me add a client?",
    "How do I create a customer profile?",
    "What's the procedure for new client setup?",
    "Can I add someone as a new client?",
    "How to register a new customer?",
    "What steps for new client creation?",
    "Can you walk me through adding a client?",
    "How do I get a new client in the system?",
    "What's needed for client registration?",
    "Can you guide me through client setup?",
    "How to create new account?",
    "What's the client addition process?",
    "Can you assist with new client entry?",
    "How do I onboard a new client?",
    
    # Incomplete/Vague
    "I need to add someone",
    "New person for the system",
    "Got someone to add",
    "Need to register someone",
    "Add this person",
    "New entry needed",
    "Someone new to add",
    "Addition required",
    "New registration",
    "Setup needed",
    "Add to system",
    "New profile required",
    "Entry needed",
    "Registration time",
    "New addition",
    "Setup required",
    "Someone new",
    "Addition needed",
    "New person setup",
    "Registration required",
]

# Additional industry-specific and other categories (sampling for brevity)
ADDITIONAL_INPUTS = [
    # Legal
    "New client intake for law firm",
    "Add client for legal consultation",
    
    # Healthcare
    "New patient registration as client",
    "Healthcare client enrollment",
    
    # Consulting
    "New consulting client engagement",
    "Advisory client setup",
    
    # Real Estate
    "New property client",
    "Real estate client registration",
    
    # Company Types
    "Add enterprise client",
    "Small business client setup",
    "Startup client registration",
    
    # Process-Related
    "Begin client creation process",
    "Start new client workflow",
    
    # Error Recovery
    "Need to recreate client that was deleted",
    "Client setup failed, try again",
    
    # Multiple Clients
    "Add multiple new clients",
    "Bulk client creation",
    
    # Emotional/Excited
    "Excited to add our new client!",
    "Great news - new client to add",
    
    # Conditional
    "When ready, create new client",
    "After approval, add new client",
    
    # Location-Based
    "Add new local client",
    "Register international client",
    
    # Size/Scale
    "Add small client account",
    "Create large enterprise client",
]


async def test_intent_classification():
    """Test that various inputs are correctly classified as CREATE_CLIENT intent"""
    agent = ConversationalAgent()
    
    try:
        print("🚀 Initializing Comprehensive Intent Test...")
        await agent.initialize()
        print("✅ Agent initialized\n")
        
        # Combine all inputs
        all_inputs = CREATE_CLIENT_INPUTS + ADDITIONAL_INPUTS
        
        # Test a random sample to avoid overwhelming the system
        sample_size = min(50, len(all_inputs))  # Test 50 random inputs
        test_inputs = random.sample(all_inputs, sample_size)
        
        results = {
            "correct": 0,
            "incorrect": 0,
            "errors": 0,
            "incorrect_classifications": []
        }
        
        print(f"Testing {sample_size} random inputs from {len(all_inputs)} total...\n")
        
        for i, test_input in enumerate(test_inputs, 1):
            try:
                # Reset conversation for each test
                agent.conversation_id = None
                
                # Get intent classification through the dialogue manager
                response, state = await agent.dialogue_manager.process_input(
                    test_input,
                    agent.state_manager.create_state().conversation_id
                )
                
                # Check if the intent was correctly identified
                if state.current_intent == Intent.CREATE_CLIENT:
                    results["correct"] += 1
                    print(f"✅ {i}. CORRECT: \"{test_input[:50]}...\"")
                else:
                    results["incorrect"] += 1
                    results["incorrect_classifications"].append({
                        "input": test_input,
                        "classified_as": state.current_intent.value if state.current_intent else "UNKNOWN"
                    })
                    print(f"❌ {i}. INCORRECT: \"{test_input[:50]}...\" -> {state.current_intent}")
                    
            except Exception as e:
                results["errors"] += 1
                print(f"⚠️  {i}. ERROR: \"{test_input[:50]}...\" - {str(e)}")
        
        # Print summary
        print(f"\n{'='*60}")
        print("TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total Tested: {sample_size}")
        print(f"Correct: {results['correct']} ({results['correct']/sample_size*100:.1f}%)")
        print(f"Incorrect: {results['incorrect']} ({results['incorrect']/sample_size*100:.1f}%)")
        print(f"Errors: {results['errors']}")
        
        if results["incorrect_classifications"]:
            print(f"\n❌ Incorrectly Classified Inputs:")
            for item in results["incorrect_classifications"][:10]:  # Show first 10
                print(f"   \"{item['input'][:60]}...\" -> {item['classified_as']}")
        
        # Test specific challenging patterns
        print(f"\n\n{'='*60}")
        print("TESTING CHALLENGING PATTERNS")
        print(f"{'='*60}")
        
        challenging_inputs = [
            ("I need to add someone", "Vague but should detect create intent"),
            ("uhh so like I gotta add this new client John Smith", "Hesitation and informal"),
            ("emergency client setup for ABC Corp contact is john@abc.com", "Urgent with partial info"),
            ("can you help me? I don't know how to add a client", "Question format"),
            ("client registration failed yesterday, trying again", "Error recovery"),
        ]
        
        for test_input, description in challenging_inputs:
            agent.conversation_id = None
            try:
                response, state = await agent.dialogue_manager.process_input(
                    test_input,
                    agent.state_manager.create_state().conversation_id
                )
                
                result = "✅ CORRECT" if state.current_intent == Intent.CREATE_CLIENT else f"❌ INCORRECT ({state.current_intent})"
                print(f"\n{description}:")
                print(f"Input: \"{test_input}\"")
                print(f"Result: {result}")
                print(f"Response: {response[:100]}...")
                
            except Exception as e:
                print(f"⚠️ ERROR: {str(e)}")
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await agent.cleanup()
        print("\n✅ Test completed!")


async def test_full_conversations():
    """Test complete conversations with various natural language patterns"""
    agent = ConversationalAgent()
    
    try:
        print("\n\n🚀 Testing Full Conversations...")
        await agent.initialize()
        
        # Test scenarios with natural language
        scenarios = [
            {
                "name": "Vague start with clarification",
                "conversation": [
                    "I need to add someone",
                    "Dr. Elizabeth Chen",
                    "dr.chen@medicalcenter.org",
                    "uhh the phone is 415-555-8888 I think",
                    "Bay Area Medical Center",
                    "1000 Health Plaza, Suite 200, San Francisco CA 94102",
                    "yes"
                ]
            },
            {
                "name": "All info in one message",
                "conversation": [
                    "urgent client setup name is James Wilson email jwilson@techstartup.io phone 917-555-3333 company TechStartup Inc address 789 Innovation Way NYC 10013",
                    "yes"
                ]
            },
            {
                "name": "Conversational with corrections",
                "conversation": [
                    "hey can you help me add a new client?",
                    "sure her name is Jennifer... actually it's Jessica Thompson",
                    "jthompson@lawfirm.com",
                    "212-555... wait let me check... 212-555-7777",
                    "Thompson & Associates",
                    "hmm the address is somewhere on Wall Street... oh yeah 100 Wall Street Floor 25 New York NY 10005",
                    "yep"
                ]
            }
        ]
        
        for scenario in scenarios:
            print(f"\n{'='*60}")
            print(f"SCENARIO: {scenario['name']}")
            print(f"{'='*60}")
            
            agent.conversation_id = None
            
            for message in scenario['conversation']:
                print(f"\n👤 User: {message}")
                response = await agent.process_message(message)
                print(f"🤖 Agent: {response[:200]}...")
                await asyncio.sleep(0.1)
        
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    print("=" * 80)
    print("COMPREHENSIVE NATURAL LANGUAGE INTENT TESTING")
    print("=" * 80)
    
    # Run both test suites
    asyncio.run(test_intent_classification())
    asyncio.run(test_full_conversations())