#!/usr/bin/env python3
"""
Test ALL 300 intent variations from test_input.md
Runs in batches to avoid overwhelming the system
"""
import asyncio
import sys
import os
import json
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.cli.agent import ConversationalAgent
from src.intent.intent_classifier import Intent, IntentClassifier
from src.models.ollama_client import OllamaClient


# Load all inputs from test_input.md
def load_test_inputs():
    """Load and parse all test inputs from test_input.md"""
    with open('test_input.md', 'r') as f:
        content = f.read()
    
    inputs = []
    lines = content.split('\n')
    
    for line in lines:
        # Extract numbered items (e.g., "1. Create a new client")
        if line.strip() and line[0].isdigit() and '. ' in line:
            # Remove the number and quotes
            text = line.split('. ', 1)[1].strip()
            text = text.strip('"')
            inputs.append(text)
    
    return inputs


async def test_intent_only(inputs, batch_size=10):
    """Test only intent classification without full dialogue processing"""
    ollama_client = OllamaClient()
    intent_classifier = IntentClassifier(ollama_client)
    
    results = {
        "total": len(inputs),
        "correct": 0,
        "incorrect": 0,
        "errors": 0,
        "by_intent": {},
        "incorrect_samples": []
    }
    
    print(f"Testing {len(inputs)} inputs in batches of {batch_size}...")
    
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        print(f"\nProcessing batch {i//batch_size + 1}/{(len(inputs) + batch_size - 1)//batch_size}...")
        
        for j, test_input in enumerate(batch):
            try:
                # Test intent classification directly
                classification = await intent_classifier.classify(test_input)
                
                if classification.intent == Intent.CREATE_CLIENT:
                    results["correct"] += 1
                    if j % 5 == 0:  # Print every 5th success for progress
                        print(f"  ✅ {i+j+1}. \"{test_input[:40]}...\"")
                else:
                    results["incorrect"] += 1
                    intent_name = classification.intent.value
                    results["by_intent"][intent_name] = results["by_intent"].get(intent_name, 0) + 1
                    
                    if len(results["incorrect_samples"]) < 20:  # Keep first 20 incorrect
                        results["incorrect_samples"].append({
                            "input": test_input,
                            "classified_as": intent_name,
                            "confidence": classification.confidence,
                            "reasoning": classification.reasoning
                        })
                    
                    print(f"  ❌ {i+j+1}. \"{test_input[:40]}...\" -> {intent_name}")
                    
            except Exception as e:
                results["errors"] += 1
                print(f"  ⚠️  {i+j+1}. ERROR: {str(e)[:50]}...")
        
        # Small delay between batches
        await asyncio.sleep(0.5)
    
    return results


async def main():
    print("="*80)
    print("TESTING ALL 300 CREATE CLIENT INTENT VARIATIONS")
    print("="*80)
    
    # Load test inputs
    try:
        inputs = load_test_inputs()
        print(f"\nLoaded {len(inputs)} test inputs from test_input.md")
    except Exception as e:
        print(f"Error loading test inputs: {e}")
        return
    
    # Run the test
    start_time = datetime.now()
    results = await test_intent_only(inputs, batch_size=20)
    end_time = datetime.now()
    
    # Print results
    print(f"\n{'='*80}")
    print("FINAL RESULTS")
    print(f"{'='*80}")
    print(f"Total Inputs Tested: {results['total']}")
    print(f"Correctly Classified: {results['correct']} ({results['correct']/results['total']*100:.1f}%)")
    print(f"Incorrectly Classified: {results['incorrect']} ({results['incorrect']/results['total']*100:.1f}%)")
    print(f"Errors: {results['errors']}")
    print(f"Test Duration: {(end_time - start_time).total_seconds():.1f} seconds")
    
    if results["by_intent"]:
        print(f"\nIncorrect Classifications by Intent:")
        for intent, count in sorted(results["by_intent"].items(), key=lambda x: x[1], reverse=True):
            print(f"  {intent}: {count}")
    
    if results["incorrect_samples"]:
        print(f"\nSample Incorrect Classifications:")
        for sample in results["incorrect_samples"][:10]:
            print(f"\n  Input: \"{sample['input']}\"")
            print(f"  Classified as: {sample['classified_as']} (confidence: {sample['confidence']:.2f})")
            if sample['reasoning']:
                print(f"  Reasoning: {sample['reasoning']}")
    
    # Save detailed results
    results_file = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nDetailed results saved to: {results_file}")
    
    # Print recommendations
    if results['correct'] / results['total'] < 0.9:
        print("\n⚠️  RECOMMENDATIONS:")
        print("- Consider fine-tuning the intent classification prompt")
        print("- Add more examples to the prompt for edge cases")
        print("- Review incorrect classifications for patterns")


if __name__ == "__main__":
    asyncio.run(main())