import logging
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from ..database.db_manager import DatabaseManager
from ..intent.intent_classifier import Intent
from ..dialogue.conversation_state import ConversationState, ConversationStatus

logger = logging.getLogger(__name__)


class ExecutionStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    CANCELLED = "CANCELLED"


@dataclass
class ExecutionResult:
    status: ExecutionStatus
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class FunctionExecutor:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.function_map = {
            Intent.CREATE_CLIENT: self._create_client,
            Intent.UPDATE_CLIENT: self._update_client,
            Intent.DELETE_CLIENT: self._delete_client,
            Intent.GET_CLIENT: self._get_client,
            Intent.CREATE_PROJECT: self._create_project,
            Intent.UPDATE_PROJECT: self._update_project,
            Intent.DELETE_PROJECT: self._delete_project,
            Intent.GET_PROJECT: self._get_project,
        }
    
    async def execute(self, state: ConversationState, confirmation: bool = False) -> ExecutionResult:
        if not state.is_complete():
            return ExecutionResult(
                status=ExecutionStatus.VALIDATION_ERROR,
                message="Cannot execute: missing required information",
                error=f"Missing slots: {state.get_missing_slots()}"
            )
        
        if state.status == ConversationStatus.CONFIRMING and not confirmation:
            return ExecutionResult(
                status=ExecutionStatus.VALIDATION_ERROR,
                message="Awaiting confirmation",
                error="User confirmation required"
            )
        
        if state.current_intent not in self.function_map:
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Unknown intent",
                error=f"No function handler for intent: {state.current_intent}"
            )
        
        try:
            handler = self.function_map[state.current_intent]
            result = await handler(state.collected_slots)
            
            state.status = ConversationStatus.COMPLETED
            return result
            
        except Exception as e:
            logger.error(f"Error executing function: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="An error occurred while processing your request",
                error=str(e)
            )
    
    async def _create_client(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            existing_clients = await self.db.search_clients({"email": slots['email']})
            if existing_clients:
                return ExecutionResult(
                    status=ExecutionStatus.VALIDATION_ERROR,
                    message=f"A client with email {slots['email']} already exists",
                    error="Duplicate email"
                )
            
            client = await self.db.create_client(slots)
            
            return ExecutionResult(
                status=ExecutionStatus.SUCCESS,
                message=f"✅ Client created successfully with ID: {client.id}",
                data=client.to_dict()
            )
        except Exception as e:
            logger.error(f"Error creating client: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to create client",
                error=str(e)
            )
    
    async def _update_client(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            client_id = slots['client_id']
            field = slots['field']
            value = slots['value']
            
            client = await self.db.get_client(client_id)
            if not client:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    message=f"Client {client_id} not found",
                    error="Client does not exist"
                )
            
            if field not in ['name', 'email', 'phone', 'company']:
                return ExecutionResult(
                    status=ExecutionStatus.VALIDATION_ERROR,
                    message=f"Invalid field: {field}",
                    error="Field must be one of: name, email, phone, company"
                )
            
            updated_client = await self.db.update_client(client_id, {field: value})
            
            return ExecutionResult(
                status=ExecutionStatus.SUCCESS,
                message=f"✅ Client {client_id} updated successfully",
                data=updated_client.to_dict()
            )
        except Exception as e:
            logger.error(f"Error updating client: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to update client",
                error=str(e)
            )
    
    async def _delete_client(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            client_id = slots['client_id']
            confirmation = slots.get('confirmation', '').lower()
            
            if confirmation != 'yes':
                return ExecutionResult(
                    status=ExecutionStatus.CANCELLED,
                    message="Delete operation cancelled",
                    error="User did not confirm deletion"
                )
            
            client = await self.db.get_client(client_id)
            if not client:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    message=f"Client {client_id} not found",
                    error="Client does not exist"
                )
            
            success = await self.db.delete_client(client_id)
            
            if success:
                return ExecutionResult(
                    status=ExecutionStatus.SUCCESS,
                    message=f"✅ Client {client_id} deleted successfully",
                    data={"client_id": client_id}
                )
            else:
                return ExecutionResult(
                    status=ExecutionStatus.FAILED,
                    message="Failed to delete client",
                    error="Database operation failed"
                )
        except Exception as e:
            logger.error(f"Error deleting client: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to delete client",
                error=str(e)
            )
    
    async def _get_client(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            search_criteria = {}
            
            if 'client_id' in slots:
                client = await self.db.get_client(slots['client_id'])
                if client:
                    return ExecutionResult(
                        status=ExecutionStatus.SUCCESS,
                        message="Client found",
                        data={"clients": [client.to_dict()]}
                    )
                else:
                    return ExecutionResult(
                        status=ExecutionStatus.NOT_FOUND,
                        message=f"Client {slots['client_id']} not found",
                        error="Client does not exist"
                    )
            
            if 'name' in slots:
                search_criteria['name'] = slots['name']
            if 'email' in slots:
                search_criteria['email'] = slots['email']
            if 'company' in slots:
                search_criteria['company'] = slots['company']
            
            clients = await self.db.search_clients(search_criteria)
            
            if clients:
                return ExecutionResult(
                    status=ExecutionStatus.SUCCESS,
                    message=f"Found {len(clients)} client(s)",
                    data={"clients": [c.to_dict() for c in clients]}
                )
            else:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    message="No clients found matching your criteria",
                    data={"clients": []}
                )
        except Exception as e:
            logger.error(f"Error searching clients: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to search clients",
                error=str(e)
            )
    
    async def _create_project(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            client = await self.db.get_client(slots['client_id'])
            if not client:
                return ExecutionResult(
                    status=ExecutionStatus.VALIDATION_ERROR,
                    message=f"Client {slots['client_id']} not found",
                    error="Invalid client ID"
                )
            
            project = await self.db.create_project(slots)
            
            return ExecutionResult(
                status=ExecutionStatus.SUCCESS,
                message=f"✅ Project created successfully with ID: {project.id}",
                data=project.to_dict()
            )
        except Exception as e:
            logger.error(f"Error creating project: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to create project",
                error=str(e)
            )
    
    async def _update_project(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            project_id = slots['project_id']
            field = slots['field']
            value = slots['value']
            
            project = await self.db.get_project(project_id)
            if not project:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    message=f"Project {project_id} not found",
                    error="Project does not exist"
                )
            
            if field not in ['name', 'description', 'budget', 'status']:
                return ExecutionResult(
                    status=ExecutionStatus.VALIDATION_ERROR,
                    message=f"Invalid field: {field}",
                    error="Field must be one of: name, description, budget, status"
                )
            
            if field == 'budget':
                try:
                    value = float(value)
                except ValueError:
                    return ExecutionResult(
                        status=ExecutionStatus.VALIDATION_ERROR,
                        message="Invalid budget value",
                        error="Budget must be a number"
                    )
            
            updated_project = await self.db.update_project(project_id, {field: value})
            
            return ExecutionResult(
                status=ExecutionStatus.SUCCESS,
                message=f"✅ Project {project_id} updated successfully",
                data=updated_project.to_dict()
            )
        except Exception as e:
            logger.error(f"Error updating project: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to update project",
                error=str(e)
            )
    
    async def _delete_project(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            project_id = slots['project_id']
            confirmation = slots.get('confirmation', '').lower()
            
            if confirmation != 'yes':
                return ExecutionResult(
                    status=ExecutionStatus.CANCELLED,
                    message="Delete operation cancelled",
                    error="User did not confirm deletion"
                )
            
            project = await self.db.get_project(project_id)
            if not project:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    message=f"Project {project_id} not found",
                    error="Project does not exist"
                )
            
            success = await self.db.delete_project(project_id)
            
            if success:
                return ExecutionResult(
                    status=ExecutionStatus.SUCCESS,
                    message=f"✅ Project {project_id} deleted successfully",
                    data={"project_id": project_id}
                )
            else:
                return ExecutionResult(
                    status=ExecutionStatus.FAILED,
                    message="Failed to delete project",
                    error="Database operation failed"
                )
        except Exception as e:
            logger.error(f"Error deleting project: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to delete project",
                error=str(e)
            )
    
    async def _get_project(self, slots: Dict[str, Any]) -> ExecutionResult:
        try:
            search_criteria = {}
            
            if 'project_id' in slots:
                project = await self.db.get_project(slots['project_id'])
                if project:
                    return ExecutionResult(
                        status=ExecutionStatus.SUCCESS,
                        message="Project found",
                        data={"projects": [project.to_dict()]}
                    )
                else:
                    return ExecutionResult(
                        status=ExecutionStatus.NOT_FOUND,
                        message=f"Project {slots['project_id']} not found",
                        error="Project does not exist"
                    )
            
            if 'name' in slots:
                search_criteria['name'] = slots['name']
            if 'client_id' in slots:
                search_criteria['client_id'] = slots['client_id']
            if 'min_budget' in slots:
                search_criteria['min_budget'] = float(slots['min_budget'])
            if 'max_budget' in slots:
                search_criteria['max_budget'] = float(slots['max_budget'])
            
            projects = await self.db.search_projects(search_criteria)
            
            if projects:
                return ExecutionResult(
                    status=ExecutionStatus.SUCCESS,
                    message=f"Found {len(projects)} project(s)",
                    data={"projects": [p.to_dict() for p in projects]}
                )
            else:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    message="No projects found matching your criteria",
                    data={"projects": []}
                )
        except Exception as e:
            logger.error(f"Error searching projects: {e}")
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                message="Failed to search projects",
                error=str(e)
            )