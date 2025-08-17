import logging
import asyncio
from typing import Optional

from ..models.ollama_client import OllamaClient
from ..intent.intent_classifier import IntentClassifier, Intent
from ..entities.entity_extractor import EntityExtractor, EntityType
from ..dialogue.conversation_state import ConversationStateManager, ConversationStatus, ConversationState
from ..dialogue.dialogue_manager import DialogueManager
from ..database.db_manager import DatabaseManager
from ..functions.function_executor import FunctionExecutor, ExecutionStatus

logger = logging.getLogger(__name__)


class ConversationalAgent:
    def __init__(self):
        self.ollama_client = OllamaClient()
        self.intent_classifier = IntentClassifier(self.ollama_client)
        self.entity_extractor = EntityExtractor(self.ollama_client)
        self.state_manager = ConversationStateManager()
        self.db_manager = DatabaseManager()
        self.dialogue_manager = DialogueManager(
            self.ollama_client,
            self.intent_classifier,
            self.entity_extractor,
            self.state_manager
        )
        self.function_executor = FunctionExecutor(self.db_manager)
        self.conversation_id: Optional[str] = None
    
    async def initialize(self):
        await self.db_manager.initialize()
        await self.ollama_client.ensure_model_loaded()
        logger.info("Agent initialized successfully")
    
    async def process_message(self, user_input: str) -> str:
        if not self.conversation_id:
            state = self.state_manager.create_state()
            self.conversation_id = state.conversation_id
        
        try:
            # Check if we're in confirming status BEFORE processing new input
            state = self.state_manager.get_state(self.conversation_id)
            if state and state.status == ConversationStatus.CONFIRMING:
                user_confirmation = user_input.lower().strip()
                if user_confirmation in ['yes', 'y', 'confirm']:
                    result = await self.function_executor.execute(state, confirmation=True)
                    
                    if result.status == ExecutionStatus.SUCCESS:
                        response = result.message
                        if result.data:
                            if 'clients' in result.data:
                                response += self._format_clients(result.data['clients'])
                            elif 'projects' in result.data:
                                response += self._format_projects(result.data['projects'])
                        
                        state.reset()
                    else:
                        response = f"❌ {result.message}"
                        if result.error:
                            response += f"\nError: {result.error}"
                        state.reset()
                elif user_confirmation in ['no', 'n', 'cancel']:
                    response = "Operation cancelled. How else can I help you?"
                    state.reset()
                else:
                    # Re-show the confirmation message
                    summary = self._generate_summary_for_intent(state)
                    response = f"I need to confirm the following action:\n\n{summary}\n\nShall I proceed? (yes/no)"
            else:
                # Only process through dialogue manager if NOT in confirming status
                response, state = await self.dialogue_manager.process_input(
                    user_input, 
                    self.conversation_id
                )
            
            await self.db_manager.log_conversation(
                conversation_id=self.conversation_id,
                user_input=user_input,
                agent_response=response,
                intent=state.current_intent.value if state.current_intent else None,
                entities=[{
                    "type": e.type.value,
                    "value": e.value,
                    "normalized_value": e.normalized_value,
                    "confidence": e.confidence
                } for e in state.conversation_history[-1].entities] if state.conversation_history else None,
                slots_filled=state.collected_slots
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return f"I encountered an error: {str(e)}. Please try again."
    
    def _format_clients(self, clients: list) -> str:
        if not clients:
            return ""
        
        output = "\n\n📋 Client Details:\n"
        for client in clients:
            output += f"\n• ID: {client['id']}\n"
            output += f"  Name: {client['name']}\n"
            output += f"  Email: {client['email']}\n"
            output += f"  Phone: {client['phone']}\n"
            output += f"  Company: {client['company']}\n"
        
        return output
    
    def _format_projects(self, projects: list) -> str:
        if not projects:
            return ""
        
        output = "\n\n📋 Project Details:\n"
        for project in projects:
            output += f"\n• ID: {project['id']}\n"
            output += f"  Name: {project['name']}\n"
            output += f"  Client: {project['client_id']}\n"
            output += f"  Budget: ${project['budget']:,.2f}\n"
            output += f"  Description: {project['description']}\n"
        
        return output
    
    def _generate_summary_for_intent(self, state: ConversationState) -> str:
        if state.current_intent == Intent.CREATE_CLIENT:
            return f"Create new client:\n" + "\n".join([
                f"- Name: {state.collected_slots.get('name', 'N/A')}",
                f"- Email: {state.collected_slots.get('email', 'N/A')}",
                f"- Phone: {state.collected_slots.get('phone', 'N/A')}",
                f"- Address: {state.collected_slots.get('address', 'N/A')}"
            ])
        elif state.current_intent == Intent.CREATE_PROJECT:
            return f"Create new project:\n" + "\n".join([
                f"- Name: {state.collected_slots.get('name', 'N/A')}",
                f"- Client ID: {state.collected_slots.get('client_id', 'N/A')}",
                f"- Description: {state.collected_slots.get('description', 'N/A')}",
                f"- Budget: ${state.collected_slots.get('budget', 'N/A')}"
            ])
        else:
            return f"{state.current_intent.value}:\n" + "\n".join([
                f"- {k.replace('_', ' ').title()}: {v}"
                for k, v in state.collected_slots.items()
            ])
    
    async def cleanup(self):
        await self.ollama_client.close()
        await self.db_manager.close()