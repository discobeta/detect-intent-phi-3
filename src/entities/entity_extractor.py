import re
import logging
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass
from enum import Enum
import json

from ..models.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class EntityType(Enum):
    PERSON_NAME = "PERSON_NAME"
    EMAIL_ADDRESS = "EMAIL_ADDRESS"
    PHONE_NUMBER = "PHONE_NUMBER"
    ADDRESS = "ADDRESS"
    COMPANY_NAME = "COMPANY_NAME"
    MONETARY_AMOUNT = "MONETARY_AMOUNT"
    PROJECT_NAME = "PROJECT_NAME"
    CLIENT_ID = "CLIENT_ID"
    PROJECT_ID = "PROJECT_ID"
    FIELD_NAME = "FIELD_NAME"
    FIELD_VALUE = "FIELD_VALUE"
    DATE_TIME = "DATE_TIME"


@dataclass
class Entity:
    type: EntityType
    value: str
    normalized_value: Optional[str] = None
    confidence: float = 1.0
    metadata: Optional[Dict[str, Any]] = None


class EntityExtractor:
    def __init__(self, ollama_client: OllamaClient):
        self.client = ollama_client
        self.validators = {
            EntityType.EMAIL_ADDRESS: self._validate_email,
            EntityType.PHONE_NUMBER: self._validate_phone,
            EntityType.ADDRESS: self._validate_address,
            EntityType.MONETARY_AMOUNT: self._validate_money,
        }
    
    async def extract(
        self, 
        text: str, 
        intent: Optional[str] = None,
        expected_entities: Optional[List[EntityType]] = None
    ) -> List[Entity]:
        llm_entities = await self._extract_with_llm(text, intent, expected_entities)
        
        regex_entities = self._extract_with_regex(text)
        
        merged_entities = self._merge_entities(llm_entities, regex_entities)
        
        validated_entities = self._validate_entities(merged_entities)
        
        return validated_entities
    
    async def _extract_with_llm(
        self,
        text: str,
        intent: Optional[str] = None,
        expected_entities: Optional[List[EntityType]] = None
    ) -> List[Entity]:
        system_prompt = self._get_extraction_prompt()
        user_prompt = self._format_extraction_prompt(text, intent, expected_entities)
        
        try:
            response = await self.client.generate_json(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.1
            )
            
            entities = []
            for entity_data in response.get("entities", []):
                entity_type = entity_data.get("type", "").upper()
                if entity_type in EntityType.__members__:
                    # Handle case where value might be a list
                    value = entity_data.get("value", "")
                    if isinstance(value, list):
                        value = value[0] if value else ""
                    
                    entities.append(Entity(
                        type=EntityType[entity_type],
                        value=str(value),
                        confidence=float(entity_data.get("confidence", 0.8)),
                        metadata=entity_data.get("metadata", {})
                    ))
            
            return entities
            
        except Exception as e:
            logger.error(f"Error extracting entities with LLM: {e}")
            return []
    
    def _extract_with_regex(self, text: str) -> List[Entity]:
        entities = []
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        for match in re.finditer(email_pattern, text):
            entities.append(Entity(
                type=EntityType.EMAIL_ADDRESS,
                value=match.group(),
                confidence=0.95
            ))
        
        phone_pattern = r'(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
        for match in re.finditer(phone_pattern, text):
            phone = match.group()
            normalized = re.sub(r'[^\d]', '', phone)
            entities.append(Entity(
                type=EntityType.PHONE_NUMBER,
                value=phone,
                normalized_value=normalized,
                confidence=0.9
            ))
        
        money_pattern = r'\$?\d+(?:,\d{3})*(?:\.\d{2})?'
        for match in re.finditer(money_pattern, text):
            value = match.group()
            # Skip if it's just a number without context (less than 100)
            normalized = re.sub(r'[^\d.]', '', value)
            try:
                if float(normalized) >= 100 or '$' in value:
                    entities.append(Entity(
                        type=EntityType.MONETARY_AMOUNT,
                        value=value,
                        normalized_value=normalized,
                        confidence=0.85
                    ))
            except ValueError:
                pass
        
        id_pattern = r'\b(CLI|PRJ|CLIENT|PROJECT)[-_]?\d{3,}\b'
        for match in re.finditer(id_pattern, text, re.IGNORECASE):
            id_value = match.group().upper()
            if id_value.startswith(('CLI', 'CLIENT')):
                entity_type = EntityType.CLIENT_ID
            
            entities.append(Entity(
                type=entity_type,
                value=id_value,
                confidence=0.95
            ))
        
        return entities
    
    def _get_extraction_prompt(self) -> str:
        return """You are an entity extraction system for a business management application that handles natural speech patterns.

Extract entities from user input which may include:
- Hesitations (uhh, umm, ehh, hmm)
- Corrections (no wait, I mean, actually)
- Filler words (like, so, yeah, okay)
- Incomplete information

Entity types to extract:
- PERSON_NAME: Full names or parts of names (handle corrections - use the FINAL corrected name)
- EMAIL_ADDRESS: Email addresses
- PHONE_NUMBER: Phone numbers in any format
- ADDRESS: Street addresses, cities, states, zip codes
- COMPANY_NAME: Company or organization names
- MONETARY_AMOUNT: Dollar amounts, budgets
- PROJECT_NAME: Project names or titles
- CLIENT_ID: Client identifiers (CLI_XXX format)
- PROJECT_ID: Project identifiers (PRJ_XXX format)
- FIELD_NAME: Database field names
- FIELD_VALUE: General values for fields

Important: When users correct themselves (e.g., "John, no wait, James"), extract the FINAL corrected value.

Return JSON with this structure:
{
    "entities": [
        {
            "type": "ENTITY_TYPE",
            "value": "extracted value",
            "confidence": 0.0-1.0,
            "metadata": {}
        }
    ]
}

Be precise and extract all relevant entities. For names, try to identify full names when possible."""
    
    def _format_extraction_prompt(
        self,
        text: str,
        intent: Optional[str] = None,
        expected_entities: Optional[List[EntityType]] = None
    ) -> str:
        prompt = f"Extract entities from this text: \"{text}\""
        
        if intent:
            prompt += f"\n\nThe user's intent is: {intent}"
        
        if expected_entities:
            entity_names = [e.value for e in expected_entities]
            prompt += f"\n\nPay special attention to these entity types: {', '.join(entity_names)}"
        
        return prompt
    
    def _merge_entities(self, llm_entities: List[Entity], regex_entities: List[Entity]) -> List[Entity]:
        merged = []
        seen_values: Set[tuple] = set()
        
        all_entities = llm_entities + regex_entities
        all_entities.sort(key=lambda e: e.confidence, reverse=True)
        
        for entity in all_entities:
            # Ensure value is a string
            value = entity.value if isinstance(entity.value, str) else str(entity.value)
            key = (entity.type, value.lower().strip())
            if key not in seen_values:
                seen_values.add(key)
                merged.append(entity)
        
        return merged
    
    def _validate_entities(self, entities: List[Entity]) -> List[Entity]:
        validated = []
        
        for entity in entities:
            if entity.type in self.validators:
                if self.validators[entity.type](entity.value):
                    validated.append(entity)
                else:
                    logger.warning(f"Invalid {entity.type}: {entity.value}")
            else:
                validated.append(entity)
        
        return validated
    
    def _validate_email(self, email: str) -> bool:
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _validate_phone(self, phone: str) -> bool:
        digits = re.sub(r'[^\d]', '', phone)
        return len(digits) >= 10 and len(digits) <= 15
    
    def _validate_address(self, address: str) -> bool:
        return len(address.strip()) > 5
    
    def _validate_money(self, amount: str) -> bool:
        try:
            value = float(re.sub(r'[^\d.]', '', amount))
            return value >= 0
        except:
            return False