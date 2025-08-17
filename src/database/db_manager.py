import os
import logging
import json
import uuid
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, update, delete

from .models import Base, Client, Project, ConversationLog

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self, database_url: Optional[str] = None):
        if not database_url:
            db_path = os.getenv("DATABASE_PATH", "./data/agent.db")
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            database_url = f"sqlite+aiosqlite:///{db_path}"
        
        self.engine = create_async_engine(database_url, echo=False)
        self.async_session = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
    
    async def initialize(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database initialized")
    
    async def create_client(self, data: Dict[str, Any]) -> Client:
        async with self.async_session() as session:
            client_id = f"CLI_{str(uuid.uuid4())[:8].upper()}"
            
            client = Client(
                id=client_id,
                name=data['name'],
                email=data['email'],
                phone=data['phone'],
                company=data.get('company', 'Independent'),
                address=data.get('address', '')
            )
            
            session.add(client)
            await session.commit()
            await session.refresh(client)
            
            logger.info(f"Created client: {client_id}")
            return client
    
    async def get_client(self, client_id: str) -> Optional[Client]:
        async with self.async_session() as session:
            result = await session.execute(
                select(Client)
                .where(Client.id == client_id)
                .options(selectinload(Client.projects))
            )
            return result.scalar_one_or_none()
    
    async def search_clients(self, search_criteria: Dict[str, Any]) -> List[Client]:
        async with self.async_session() as session:
            query = select(Client).where(Client.is_active == True)
            
            if 'name' in search_criteria:
                query = query.where(Client.name.ilike(f"%{search_criteria['name']}%"))
            if 'email' in search_criteria:
                query = query.where(Client.email.ilike(f"%{search_criteria['email']}%"))
            if 'company' in search_criteria:
                query = query.where(Client.company.ilike(f"%{search_criteria['company']}%"))
            
            result = await session.execute(query)
            return result.scalars().all()
    
    async def update_client(self, client_id: str, updates: Dict[str, Any]) -> Optional[Client]:
        async with self.async_session() as session:
            client = await self.get_client(client_id)
            if not client:
                return None
            
            stmt = (
                update(Client)
                .where(Client.id == client_id)
                .values(**updates, updated_at=datetime.utcnow())
            )
            
            await session.execute(stmt)
            await session.commit()
            
            return await self.get_client(client_id)
    
    async def delete_client(self, client_id: str) -> bool:
        async with self.async_session() as session:
            client = await self.get_client(client_id)
            if not client:
                return False
            
            stmt = (
                update(Client)
                .where(Client.id == client_id)
                .values(is_active=False, updated_at=datetime.utcnow())
            )
            
            await session.execute(stmt)
            await session.commit()
            
            logger.info(f"Soft deleted client: {client_id}")
            return True
    
    async def create_project(self, data: Dict[str, Any]) -> Project:
        async with self.async_session() as session:
            project_id = f"PRJ_{str(uuid.uuid4())[:8].upper()}"
            
            project = Project(
                id=project_id,
                name=data['name'],
                client_id=data['client_id'],
                description=data.get('description', ''),
                budget=float(data.get('budget', 0))
            )
            
            session.add(project)
            await session.commit()
            await session.refresh(project)
            
            logger.info(f"Created project: {project_id}")
            return project
    
    async def get_project(self, project_id: str) -> Optional[Project]:
        async with self.async_session() as session:
            result = await session.execute(
                select(Project)
                .where(Project.id == project_id)
                .options(selectinload(Project.client))
            )
            return result.scalar_one_or_none()
    
    async def search_projects(self, search_criteria: Dict[str, Any]) -> List[Project]:
        async with self.async_session() as session:
            query = select(Project).where(Project.status == 'active')
            
            if 'name' in search_criteria:
                query = query.where(Project.name.ilike(f"%{search_criteria['name']}%"))
            if 'client_id' in search_criteria:
                query = query.where(Project.client_id == search_criteria['client_id'])
            if 'min_budget' in search_criteria:
                query = query.where(Project.budget >= search_criteria['min_budget'])
            if 'max_budget' in search_criteria:
                query = query.where(Project.budget <= search_criteria['max_budget'])
            
            result = await session.execute(query.options(selectinload(Project.client)))
            return result.scalars().all()
    
    async def update_project(self, project_id: str, updates: Dict[str, Any]) -> Optional[Project]:
        async with self.async_session() as session:
            project = await self.get_project(project_id)
            if not project:
                return None
            
            stmt = (
                update(Project)
                .where(Project.id == project_id)
                .values(**updates, updated_at=datetime.utcnow())
            )
            
            await session.execute(stmt)
            await session.commit()
            
            return await self.get_project(project_id)
    
    async def delete_project(self, project_id: str) -> bool:
        async with self.async_session() as session:
            project = await self.get_project(project_id)
            if not project:
                return False
            
            stmt = (
                update(Project)
                .where(Project.id == project_id)
                .values(status='deleted', updated_at=datetime.utcnow())
            )
            
            await session.execute(stmt)
            await session.commit()
            
            logger.info(f"Soft deleted project: {project_id}")
            return True
    
    async def log_conversation(
        self,
        conversation_id: str,
        user_input: str,
        agent_response: str,
        intent: Optional[str] = None,
        entities: Optional[List[Dict]] = None,
        slots_filled: Optional[Dict] = None
    ):
        async with self.async_session() as session:
            log_entry = ConversationLog(
                id=str(uuid.uuid4()),
                conversation_id=conversation_id,
                user_input=user_input,
                agent_response=agent_response,
                intent=intent,
                entities=json.dumps(entities) if entities else None,
                slots_filled=json.dumps(slots_filled) if slots_filled else None
            )
            
            session.add(log_entry)
            await session.commit()
    
    async def close(self):
        await self.engine.dispose()