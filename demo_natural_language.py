#!/usr/bin/env python3
"""
Demo showing natural language capabilities
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent


async def demo_natural_language():
    agent = ConversationalAgent()
    
    try:
        print("🚀 Natural Language Demo...")
        await agent.initialize()
        print("✅ Agent ready!\n")
        
        demos = [
            {
                "title": "Complete info with hesitations",
                "input": "uhh I need to create a new client, his name is ehh Michael Johnson, wait no Michael Johnston with a T, email is m.johnston@techcorp.com, phone is uhm 917-555-0123, and he works at let me think TechCorp Industries, address is 123 Park Ave Suite 1500 New York NY 10017"
            },
            {
                "title": "Natural corrections",
                "input": "so I want to add a new client named Sarah Williams, actually Sarah Wilson, email sarah.wilson@designstudio.com phone 646-555-9876 company Creative Design Studio address 456 Broadway Floor 8 New York NY 10013"
            },
            {
                "title": "Informal language",
                "input": "hey gotta add a client real quick, name's Jessica Martinez, jmartinez@lawfirm.com, phone like 718-555-2222, she's with Martinez & Associates Law Firm at 321 Court Street Brooklyn NY 11201"
            }
        ]
        
        for demo in demos:
            print(f"\n{'='*60}")
            print(f"DEMO: {demo['title']}")
            print(f"{'='*60}")
            
            agent.conversation_id = None
            
            print(f"\n👤 User: {demo['input']}")
            response = await agent.process_message(demo['input'])
            print(f"\n🤖 Agent: {response}")
            
            # If we got to confirmation, confirm it
            if "Shall I proceed?" in response:
                print(f"\n👤 User: yes")
                response = await agent.process_message("yes")
                print(f"\n🤖 Agent: {response}")
        
        print("\n\n✅ Demo completed!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(demo_natural_language())