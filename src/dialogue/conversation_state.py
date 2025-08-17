import uuid
import json
import logging
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum

from ..intent.intent_classifier import Intent
from ..entities.entity_extractor import Entity, EntityType

logger = logging.getLogger(__name__)


class ConversationStatus(Enum):
    ACTIVE = "ACTIVE"
    COLLECTING_SLOTS = "COLLECTING_SLOTS"
    CONFIRMING = "CONFIRMING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    TIMEOUT = "TIMEOUT"


@dataclass
class SlotDefinition:
    name: str
    entity_type: EntityType
    required: bool = True
    prompt: str = ""
    validation_fn: Optional[callable] = None
    options: Optional[List[str]] = None


@dataclass
class ConversationTurn:
    timestamp: datetime
    user_input: str
    agent_response: str
    intent: Optional[Intent] = None
    entities: List[Entity] = field(default_factory=list)
    slots_filled: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConversationState:
    conversation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: ConversationStatus = ConversationStatus.ACTIVE
    current_intent: Optional[Intent] = None
    collected_slots: Dict[str, Any] = field(default_factory=dict)
    required_slots: Dict[str, SlotDefinition] = field(default_factory=dict)
    conversation_history: List[ConversationTurn] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def update_slot(self, slot_name: str, value: Any) -> None:
        self.collected_slots[slot_name] = value
        self.updated_at = datetime.now()
        logger.info(f"Updated slot {slot_name} with value: {value}")
    
    def get_missing_slots(self) -> List[str]:
        missing = []
        for slot_name, slot_def in self.required_slots.items():
            if slot_def.required and slot_name not in self.collected_slots:
                missing.append(slot_name)
        return missing
    
    def is_complete(self) -> bool:
        return len(self.get_missing_slots()) == 0
    
    def get_next_missing_slot(self) -> Optional[SlotDefinition]:
        missing = self.get_missing_slots()
        if missing:
            return self.required_slots[missing[0]]
        return None
    
    def add_turn(self, turn: ConversationTurn) -> None:
        self.conversation_history.append(turn)
        self.updated_at = datetime.now()
        
        for entity in turn.entities:
            self._try_fill_slot_from_entity(entity)
    
    def _try_fill_slot_from_entity(self, entity: Entity) -> bool:
        for slot_name, slot_def in self.required_slots.items():
            if slot_name not in self.collected_slots and slot_def.entity_type == entity.type:
                if slot_def.validation_fn:
                    if slot_def.validation_fn(entity.value):
                        self.update_slot(slot_name, entity.normalized_value or entity.value)
                        return True
                else:
                    self.update_slot(slot_name, entity.normalized_value or entity.value)
                    return True
        return False
    
    def reset(self) -> None:
        self.collected_slots.clear()
        self.status = ConversationStatus.ACTIVE
        self.current_intent = None
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "conversation_id": self.conversation_id,
            "status": self.status.value,
            "current_intent": self.current_intent.value if self.current_intent else None,
            "collected_slots": self.collected_slots,
            "missing_slots": self.get_missing_slots(),
            "is_complete": self.is_complete(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "turn_count": len(self.conversation_history)
        }


class ConversationStateManager:
    def __init__(self, timeout_minutes: int = 30):
        self.states: Dict[str, ConversationState] = {}
        self.timeout_minutes = timeout_minutes
        self.slot_definitions = self._initialize_slot_definitions()
    
    def _initialize_slot_definitions(self) -> Dict[Intent, Dict[str, SlotDefinition]]:
        return {
            Intent.CREATE_CLIENT: {
                "name": SlotDefinition(
                    name="name",
                    entity_type=EntityType.PERSON_NAME,
                    prompt="What's the client's full name?",
                    required=True
                ),
                "email": SlotDefinition(
                    name="email",
                    entity_type=EntityType.EMAIL_ADDRESS,
                    prompt="What's their email address?",
                    required=True
                ),
                "phone": SlotDefinition(
                    name="phone",
                    entity_type=EntityType.PHONE_NUMBER,
                    prompt="What's their phone number?",
                    required=True
                ),
                "address": SlotDefinition(
                    name="address",
                    entity_type=EntityType.ADDRESS,
                    prompt="What's their address?",
                    required=True
                )
            },
            Intent.UPDATE_CLIENT: {
                "client_id": SlotDefinition(
                    name="client_id",
                    entity_type=EntityType.CLIENT_ID,
                    prompt="Which client would you like to update? (provide client ID)",
                    required=True
                ),
                "field": SlotDefinition(
                    name="field",
                    entity_type=EntityType.FIELD_NAME,
                    prompt="Which field would you like to update? (name, email, phone, or company)",
                    required=True,
                    options=["name", "email", "phone", "company"]
                ),
                "value": SlotDefinition(
                    name="value",
                    entity_type=EntityType.FIELD_VALUE,
                    prompt="What's the new value?",
                    required=True
                )
            },
            Intent.DELETE_CLIENT: {
                "client_id": SlotDefinition(
                    name="client_id",
                    entity_type=EntityType.CLIENT_ID,
                    prompt="Which client would you like to delete? (provide client ID)",
                    required=True
                ),
                "confirmation": SlotDefinition(
                    name="confirmation",
                    entity_type=EntityType.FIELD_VALUE,
                    prompt="Are you sure you want to delete this client? (yes/no)",
                    required=True,
                    options=["yes", "no"]
                )
            }
        }
    
    def create_state(self, conversation_id: Optional[str] = None) -> ConversationState:
        state = ConversationState(
            conversation_id=conversation_id or str(uuid.uuid4())
        )
        self.states[state.conversation_id] = state
        return state
    
    def get_state(self, conversation_id: str) -> Optional[ConversationState]:
        state = self.states.get(conversation_id)
        
        if state and self._is_expired(state):
            state.status = ConversationStatus.TIMEOUT
            del self.states[conversation_id]
            return None
        
        return state
    
    def update_intent(self, conversation_id: str, intent: Intent) -> ConversationState:
        state = self.get_state(conversation_id)
        if not state:
            state = self.create_state(conversation_id)
        
        state.current_intent = intent
        state.status = ConversationStatus.COLLECTING_SLOTS
        
        if intent in self.slot_definitions:
            state.required_slots = self.slot_definitions[intent].copy()
        
        return state
    
    def _is_expired(self, state: ConversationState) -> bool:
        if state.status in [ConversationStatus.COMPLETED, ConversationStatus.CANCELLED]:
            return False
        
        expiry_time = state.updated_at + timedelta(minutes=self.timeout_minutes)
        return datetime.now() > expiry_time
    
    def cleanup_expired(self) -> int:
        expired_ids = []
        for conv_id, state in self.states.items():
            if self._is_expired(state):
                expired_ids.append(conv_id)
        
        for conv_id in expired_ids:
            del self.states[conv_id]
        
        return len(expired_ids)