import pytest
from datetime import datetime, timedelta
from src.dialogue.conversation_state import (
    ConversationState, 
    ConversationStateManager,
    ConversationStatus,
    SlotDefinition,
    ConversationTurn
)
from src.entities.entity_extractor import Entity, EntityType
from src.intent.intent_classifier import Intent


class TestConversationState:
    def test_initial_state(self):
        state = ConversationState()
        
        assert state.status == ConversationStatus.ACTIVE
        assert state.current_intent is None
        assert len(state.collected_slots) == 0
        assert len(state.conversation_history) == 0
        assert state.is_complete() == True
    
    def test_update_slot(self):
        state = ConversationState()
        
        state.update_slot("name", "John Doe")
        
        assert state.collected_slots["name"] == "John Doe"
        assert state.updated_at > state.created_at
    
    def test_missing_slots(self):
        state = ConversationState()
        state.required_slots = {
            "name": SlotDefinition("name", EntityType.PERSON_NAME),
            "email": SlotDefinition("email", EntityType.EMAIL_ADDRESS)
        }
        
        assert state.get_missing_slots() == ["name", "email"]
        
        state.update_slot("name", "John Doe")
        assert state.get_missing_slots() == ["email"]
        
        state.update_slot("email", "john@example.com")
        assert state.get_missing_slots() == []
        assert state.is_complete() == True
    
    def test_fill_slot_from_entity(self):
        state = ConversationState()
        state.required_slots = {
            "email": SlotDefinition("email", EntityType.EMAIL_ADDRESS)
        }
        
        entity = Entity(
            type=EntityType.EMAIL_ADDRESS,
            value="test@example.com"
        )
        
        result = state._try_fill_slot_from_entity(entity)
        
        assert result == True
        assert state.collected_slots["email"] == "test@example.com"
    
    def test_reset_state(self):
        state = ConversationState()
        state.current_intent = Intent.CREATE_CLIENT
        state.collected_slots = {"name": "John", "email": "john@example.com"}
        state.status = ConversationStatus.COLLECTING_SLOTS
        
        state.reset()
        
        assert len(state.collected_slots) == 0
        assert state.status == ConversationStatus.ACTIVE
        assert state.current_intent is None


class TestConversationStateManager:
    def test_create_state(self):
        manager = ConversationStateManager()
        
        state = manager.create_state()
        
        assert state.conversation_id is not None
        assert state.conversation_id in manager.states
    
    def test_get_state(self):
        manager = ConversationStateManager()
        state = manager.create_state()
        conv_id = state.conversation_id
        
        retrieved_state = manager.get_state(conv_id)
        
        assert retrieved_state is not None
        assert retrieved_state.conversation_id == conv_id
    
    def test_update_intent(self):
        manager = ConversationStateManager()
        state = manager.create_state()
        
        updated_state = manager.update_intent(state.conversation_id, Intent.CREATE_CLIENT)
        
        assert updated_state.current_intent == Intent.CREATE_CLIENT
        assert updated_state.status == ConversationStatus.COLLECTING_SLOTS
        assert len(updated_state.required_slots) == 4
    
    def test_expired_state_cleanup(self):
        manager = ConversationStateManager(timeout_minutes=0)
        state = manager.create_state()
        conv_id = state.conversation_id
        
        state.updated_at = datetime.now() - timedelta(minutes=1)
        
        retrieved_state = manager.get_state(conv_id)
        
        assert retrieved_state is None
        assert conv_id not in manager.states
    
    def test_slot_definitions_for_intents(self):
        manager = ConversationStateManager()
        
        create_client_slots = manager.slot_definitions[Intent.CREATE_CLIENT]
        assert "name" in create_client_slots
        assert "email" in create_client_slots
        assert "phone" in create_client_slots
        assert "company" in create_client_slots
        
        update_client_slots = manager.slot_definitions[Intent.UPDATE_CLIENT]
        assert "client_id" in update_client_slots
        assert "field" in update_client_slots
        assert "value" in update_client_slots