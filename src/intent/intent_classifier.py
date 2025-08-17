import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json

from ..models.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class Intent(Enum):
    CREATE_CLIENT = "CREATE_CLIENT"
    UPDATE_CLIENT = "UPDATE_CLIENT"
    DELETE_CLIENT = "DELETE_CLIENT"
    GET_CLIENT = "GET_CLIENT"
    CREATE_PROJECT = "CREATE_PROJECT"
    UPDATE_PROJECT = "UPDATE_PROJECT"
    DELETE_PROJECT = "DELETE_PROJECT"
    GET_PROJECT = "GET_PROJECT"
    UNKNOWN = "UNKNOWN"
    GREETING = "GREETING"
    HELP = "HELP"
    CANCEL = "CANCEL"


@dataclass
class IntentClassification:
    intent: Intent
    confidence: float
    raw_intent: str
    reasoning: Optional[str] = None


class IntentClassifier:
    def __init__(self, ollama_client: OllamaClient):
        self.client = ollama_client
        self.intent_mappings = {
            # Create client variations
            "create_client": Intent.CREATE_CLIENT,
            "add_client": Intent.CREATE_CLIENT,
            "new_client": Intent.CREATE_CLIENT,
            "register_client": Intent.CREATE_CLIENT,
            "setup_client": Intent.CREATE_CLIENT,
            "client_setup": Intent.CREATE_CLIENT,
            "add_customer": Intent.CREATE_CLIENT,
            "create_customer": Intent.CREATE_CLIENT,
            "new_customer": Intent.CREATE_CLIENT,
            "register_customer": Intent.CREATE_CLIENT,
            "customer_setup": Intent.CREATE_CLIENT,
            "add_account": Intent.CREATE_CLIENT,
            "create_account": Intent.CREATE_CLIENT,
            "new_account": Intent.CREATE_CLIENT,
            "client_registration": Intent.CREATE_CLIENT,
            "customer_registration": Intent.CREATE_CLIENT,
            "onboard_client": Intent.CREATE_CLIENT,
            "client_onboarding": Intent.CREATE_CLIENT,
            "client_intake": Intent.CREATE_CLIENT,
            "add_someone": Intent.CREATE_CLIENT,
            "register_someone": Intent.CREATE_CLIENT,
            "new_person": Intent.CREATE_CLIENT,
            "client_creation": Intent.CREATE_CLIENT,
            "client_addition": Intent.CREATE_CLIENT,
            "customer_addition": Intent.CREATE_CLIENT,
            
            # Update variations
            "update_client": Intent.UPDATE_CLIENT,
            "edit_client": Intent.UPDATE_CLIENT,
            "modify_client": Intent.UPDATE_CLIENT,
            "change_client": Intent.UPDATE_CLIENT,
            "update_customer": Intent.UPDATE_CLIENT,
            "edit_customer": Intent.UPDATE_CLIENT,
            
            # Delete variations
            "delete_client": Intent.DELETE_CLIENT,
            "remove_client": Intent.DELETE_CLIENT,
            "delete_customer": Intent.DELETE_CLIENT,
            "remove_customer": Intent.DELETE_CLIENT,
            
            # Get/Search variations
            "get_client": Intent.GET_CLIENT,
            "find_client": Intent.GET_CLIENT,
            "search_client": Intent.GET_CLIENT,
            "show_client": Intent.GET_CLIENT,
            "list_client": Intent.GET_CLIENT,
            "view_client": Intent.GET_CLIENT,
            "get_customer": Intent.GET_CLIENT,
            "find_customer": Intent.GET_CLIENT,
            
            # Project operations
            "create_project": Intent.CREATE_PROJECT,
            "add_project": Intent.CREATE_PROJECT,
            "new_project": Intent.CREATE_PROJECT,
            "update_project": Intent.UPDATE_PROJECT,
            "edit_project": Intent.UPDATE_PROJECT,
            "modify_project": Intent.UPDATE_PROJECT,
            "delete_project": Intent.DELETE_PROJECT,
            "remove_project": Intent.DELETE_PROJECT,
            "get_project": Intent.GET_PROJECT,
            "find_project": Intent.GET_PROJECT,
            "search_project": Intent.GET_PROJECT,
            "show_project": Intent.GET_PROJECT,
            
            # Other intents
            "hello": Intent.GREETING,
            "hi": Intent.GREETING,
            "hey": Intent.GREETING,
            "help": Intent.HELP,
            "cancel": Intent.CANCEL,
            "stop": Intent.CANCEL,
            "exit": Intent.CANCEL,
            "quit": Intent.CANCEL,
        }
    
    async def classify(self, user_input: str, context: Optional[List[Dict]] = None) -> IntentClassification:
        system_prompt = self._get_classification_prompt()
        user_prompt = self._format_user_prompt(user_input, context)
        
        try:
            response = await self.client.generate_json(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.1
            )
            
            raw_intent = response.get("intent", "unknown").lower()
            confidence = float(response.get("confidence", 0.0))
            reasoning = response.get("reasoning", "")
            
            intent = self._map_to_intent(raw_intent)
            
            if intent == Intent.UNKNOWN and confidence < 0.3:
                intent = Intent.HELP
            
            return IntentClassification(
                intent=intent,
                confidence=confidence,
                raw_intent=raw_intent,
                reasoning=reasoning
            )
            
        except Exception as e:
            logger.error(f"Error classifying intent: {e}")
            return IntentClassification(
                intent=Intent.UNKNOWN,
                confidence=0.0,
                raw_intent="error",
                reasoning=str(e)
            )
    
    def _get_classification_prompt(self) -> str:
        return """You are an intent classification system for a business management application that handles natural speech patterns.
        
Your task is to classify user input which may include:
- Hesitations (uhh, umm, ehh, hmm, let me think)
- Filler words (like, so, yeah, okay, well)
- Informal language (gotta, wanna, gonna, real quick)
- Corrections (no wait, I mean, actually)

Classify into one of these intents:
- create_client: User wants to create/add/register a new client or customer. This includes:
  * Direct: "create client", "add client", "new client", "register client", "setup client"
  * Customer variants: "add customer", "new customer", "create customer account"
  * Casual: "I need to add someone", "got a new client", "signed a new client"
  * Business context: "prospect converted", "contract signed", "new deal closed"
  * Questions: "how do I add a client?", "can you create a client?"
  * Urgent: "urgent client setup", "ASAP client creation", "rush client addition"
  * Vague: "need to add someone", "new person", "someone new to register"
  * With info: "add John Smith as client", "create client for ABC Company"
  * Process: "begin client creation", "start client setup", "initiate registration"
  
- update_client: User wants to update/edit/modify existing client information
- delete_client: User wants to delete/remove a client
- get_client: User wants to retrieve/find/search/view client information
- create_project: User wants to create/add a new project
- update_project: User wants to update/edit existing project information
- delete_project: User wants to delete/remove a project
- get_project: User wants to retrieve/find/search for project information
- greeting: User is greeting the system (hi, hello, hey)
- help: User is asking for help or doesn't know what to do
- cancel: User wants to cancel current operation
- unknown: Intent is unclear or not in the above categories

Important: Focus on the core intent, ignoring hesitations and filler words.

Return a JSON object with:
{
    "intent": "the_classified_intent",
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation of why this intent was chosen"
}

Examples:
- "I want to create a new client" -> {"intent": "create_client", "confidence": 0.95}
- "Show me all projects for John" -> {"intent": "get_project", "confidence": 0.85}
- "hello" -> {"intent": "greeting", "confidence": 0.99}
"""

    def _format_user_prompt(self, user_input: str, context: Optional[List[Dict]] = None) -> str:
        prompt = f"Classify this user input: \"{user_input}\""
        
        if context and len(context) > 0:
            recent_context = context[-3:]
            context_str = "\n".join([f"- {c.get('role', 'user')}: {c.get('content', '')}" for c in recent_context])
            prompt += f"\n\nRecent conversation context:\n{context_str}"
        
        return prompt
    
    def _map_to_intent(self, raw_intent: str) -> Intent:
        raw_intent = raw_intent.lower().strip()
        
        if raw_intent in self.intent_mappings:
            return self.intent_mappings[raw_intent]
        
        for key, intent in self.intent_mappings.items():
            if key in raw_intent or raw_intent in key:
                return intent
        
        return Intent.UNKNOWN