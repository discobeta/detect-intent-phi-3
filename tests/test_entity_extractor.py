import pytest
from src.entities.entity_extractor import EntityExtractor, Entity, EntityType
from unittest.mock import Mock, AsyncMock


class TestEntityExtractor:
    def test_email_regex_extraction(self):
        extractor = EntityExtractor(Mock())
        text = "My email is john.doe@example.com"
        
        entities = extractor._extract_with_regex(text)
        
        assert len(entities) == 1
        assert entities[0].type == EntityType.EMAIL_ADDRESS
        assert entities[0].value == "john.doe@example.com"
    
    def test_phone_regex_extraction(self):
        extractor = EntityExtractor(Mock())
        text = "Call me at 555-123-4567 or (555) 987-6543"
        
        entities = extractor._extract_with_regex(text)
        phone_entities = [e for e in entities if e.type == EntityType.PHONE_NUMBER]
        
        assert len(phone_entities) == 2
        assert phone_entities[0].normalized_value == "5551234567"
        assert phone_entities[1].normalized_value == "5559876543"
    
    def test_money_regex_extraction(self):
        extractor = EntityExtractor(Mock())
        text = "The budget is $50,000.00"
        
        entities = extractor._extract_with_regex(text)
        money_entities = [e for e in entities if e.type == EntityType.MONETARY_AMOUNT]
        
        assert len(money_entities) == 1
        assert money_entities[0].value == "$50,000.00"
        assert money_entities[0].normalized_value == "50000.00"
    
    def test_client_id_extraction(self):
        extractor = EntityExtractor(Mock())
        text = "Update client CLI_12345 and PROJECT_789"
        
        entities = extractor._extract_with_regex(text)
        
        client_ids = [e for e in entities if e.type == EntityType.CLIENT_ID]
        project_ids = [e for e in entities if e.type == EntityType.PROJECT_ID]
        
        assert len(client_ids) == 1
        assert client_ids[0].value == "CLI_12345"
        
        assert len(project_ids) == 1
        assert project_ids[0].value == "PROJECT_789"
    
    def test_email_validation(self):
        extractor = EntityExtractor(Mock())
        
        assert extractor._validate_email("valid@email.com") == True
        assert extractor._validate_email("invalid.email") == False
        assert extractor._validate_email("@invalid.com") == False
        assert extractor._validate_email("invalid@") == False
    
    def test_phone_validation(self):
        extractor = EntityExtractor(Mock())
        
        assert extractor._validate_phone("555-123-4567") == True
        assert extractor._validate_phone("(555) 123-4567") == True
        assert extractor._validate_phone("123") == False
        assert extractor._validate_phone("555-CALL-NOW") == False
    
    def test_merge_entities_deduplication(self):
        extractor = EntityExtractor(Mock())
        
        entity1 = Entity(
            type=EntityType.EMAIL_ADDRESS,
            value="test@example.com",
            confidence=0.8
        )
        entity2 = Entity(
            type=EntityType.EMAIL_ADDRESS,
            value="TEST@EXAMPLE.COM",
            confidence=0.9
        )
        entity3 = Entity(
            type=EntityType.PHONE_NUMBER,
            value="555-1234",
            confidence=0.7
        )
        
        merged = extractor._merge_entities([entity1, entity3], [entity2])
        
        assert len(merged) == 2
        email_entities = [e for e in merged if e.type == EntityType.EMAIL_ADDRESS]
        assert len(email_entities) == 1
        assert email_entities[0].confidence == 0.9