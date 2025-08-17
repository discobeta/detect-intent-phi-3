import logging
from typing import Dict, List, Optional, Tuple
import asyncio

from ..models.ollama_client import OllamaClient
from ..intent.intent_classifier import IntentClassifier, Intent
from ..entities.entity_extractor import EntityExtractor, Entity, EntityType
from .conversation_state import (
    ConversationState, 
    ConversationStateManager, 
    ConversationTurn,
    ConversationStatus
)

logger = logging.getLogger(__name__)


class DialogueManager:
    def __init__(
        self,
        ollama_client: OllamaClient,
        intent_classifier: IntentClassifier,
        entity_extractor: EntityExtractor,
        state_manager: ConversationStateManager
    ):
        self.client = ollama_client
        self.intent_classifier = intent_classifier
        self.entity_extractor = entity_extractor
        self.state_manager = state_manager
        self.response_templates = self._load_response_templates()
    
    async def process_input(
        self,
        user_input: str,
        conversation_id: str
    ) -> Tuple[str, ConversationState]:
        state = self.state_manager.get_state(conversation_id)
        if not state:
            state = self.state_manager.create_state(conversation_id)
        
        context = []
        for turn in state.conversation_history[-5:]:
            context.append({"role": "user", "content": turn.user_input})
            context.append({"role": "assistant", "content": turn.agent_response})
        
        intent_result = await self.intent_classifier.classify(user_input, context)
        
        entities = await self.entity_extractor.extract(
            user_input,
            intent_result.intent.value if intent_result.intent else None
        )
        
        if intent_result.intent == Intent.CANCEL:
            response = self._handle_cancel(state)
        elif intent_result.intent == Intent.HELP:
            response = self._handle_help(state)
        elif intent_result.intent == Intent.GREETING:
            response = self._handle_greeting(state)
        elif state.status == ConversationStatus.COLLECTING_SLOTS:
            response = await self._handle_slot_collection(state, user_input, entities)
        else:
            response = await self._handle_new_intent(state, intent_result.intent, entities)
        
        turn = ConversationTurn(
            timestamp=state.updated_at,
            user_input=user_input,
            agent_response=response,
            intent=intent_result.intent,
            entities=entities,
            slots_filled=state.collected_slots.copy()
        )
        state.add_turn(turn)
        
        return response, state
    
    async def _handle_new_intent(
        self,
        state: ConversationState,
        intent: Intent,
        entities: List[Entity]
    ) -> str:
        if intent in [Intent.UNKNOWN]:
            return "I'm not sure what you'd like to do. You can:\n- Create a new client or project\n- Update existing information\n- Search for clients or projects\n- Delete records\n\nWhat would you like to do?"
        
        state = self.state_manager.update_intent(state.conversation_id, intent)
        
        for entity in entities:
            state._try_fill_slot_from_entity(entity)
        
        if state.is_complete():
            return await self._generate_confirmation_response(state)
        else:
            return await self._generate_slot_prompt(state)
    
    async def _handle_slot_collection(
        self,
        state: ConversationState,
        user_input: str,
        entities: List[Entity]
    ) -> str:
        # Ensure user_input is a string
        if not isinstance(user_input, str):
            logger.error(f"Expected string for user_input, got {type(user_input)}: {user_input}")
            user_input = str(user_input)
            
        if user_input.lower() in ['cancel', 'stop', 'quit']:
            return self._handle_cancel(state)
        
        if entities:
            for entity in entities:
                state._try_fill_slot_from_entity(entity)
        else:
            missing_slots = state.get_missing_slots()
            if missing_slots:
                current_slot = state.required_slots[missing_slots[0]]
                
                if current_slot.entity_type == EntityType.FIELD_VALUE:
                    state.update_slot(missing_slots[0], user_input.strip())
                elif current_slot.name == "company" and user_input.lower() in ["i dunno", "i don't know", "no company", "none", "n/a"]:
                    state.update_slot("company", "Independent")
                elif missing_slots[0] == "description" and user_input.lower() in ["i dunno", "i don't know", "none"]:
                    state.update_slot("description", "No description provided")
        
        if state.is_complete():
            return await self._generate_confirmation_response(state)
        else:
            return await self._generate_slot_prompt(state)
    
    async def _generate_slot_prompt(self, state: ConversationState) -> str:
        missing_slot = state.get_next_missing_slot()
        if not missing_slot:
            return "I have all the information I need!"
        
        collected_summary = self._summarize_collected_slots(state)
        
        if state.conversation_history:
            prompt = f"I'm collecting information to {state.current_intent.value.lower().replace('_', ' ')}.\n"
            if collected_summary:
                prompt += f"\nSo far I have:\n{collected_summary}\n"
            prompt += f"\n{missing_slot.prompt}"
        else:
            prompt = f"I'll help you {state.current_intent.value.lower().replace('_', ' ')}. "
            prompt += f"I'll need some information.\n\n{missing_slot.prompt}"
        
        if missing_slot.options:
            prompt += f" Options: {', '.join(missing_slot.options)}"
        
        return prompt
    
    async def _generate_confirmation_response(self, state: ConversationState) -> str:
        summary = self._generate_complete_summary(state)
        
        confirmation_prompt = f"Great! I have all the information needed to {state.current_intent.value.lower().replace('_', ' ')}:\n\n"
        confirmation_prompt += summary
        confirmation_prompt += "\n\nShall I proceed with this action? (yes/no)"
        
        state.status = ConversationStatus.CONFIRMING
        
        return confirmation_prompt
    
    def _summarize_collected_slots(self, state: ConversationState) -> str:
        if not state.collected_slots:
            return ""
        
        lines = []
        for slot_name, value in state.collected_slots.items():
            formatted_name = slot_name.replace('_', ' ').title()
            lines.append(f"- {formatted_name}: {value}")
        
        return "\n".join(lines)
    
    def _generate_complete_summary(self, state: ConversationState) -> str:
        lines = []
        
        for slot_name, slot_def in state.required_slots.items():
            if slot_name in state.collected_slots:
                formatted_name = slot_name.replace('_', ' ').title()
                value = state.collected_slots[slot_name]
                lines.append(f"- {formatted_name}: {value}")
        
        return "\n".join(lines)
    
    def _handle_cancel(self, state: ConversationState) -> str:
        state.status = ConversationStatus.CANCELLED
        state.reset()
        return "Operation cancelled. How can I help you?"
    
    def _handle_help(self, state: ConversationState) -> str:
        return """I can help you manage clients and projects. Here's what I can do:

**Client Management:**
- Create new client (I'll ask for name, email, phone, company)
- Update client information
- Delete clients
- Search for clients

**Project Management:**
- Create new project (I'll ask for name, client, description, budget)
- Update project details
- Delete projects
- Search for projects

Just tell me what you'd like to do!"""
    
    def _handle_greeting(self, state: ConversationState) -> str:
        return "Hello! I'm here to help you manage clients and projects. What would you like to do today?"
    
    def _load_response_templates(self) -> Dict[str, str]:
        return {
            "greeting": "Hello! How can I help you today?",
            "help": "I can help you create, update, search, or delete clients and projects.",
            "cancel": "Operation cancelled.",
            "error": "I encountered an error. Please try again.",
            "unknown": "I didn't understand that. Could you please rephrase?"
        }