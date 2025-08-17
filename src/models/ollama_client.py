import os
import json
import logging
from typing import Dict, Any, Optional, AsyncIterator
from ollama import AsyncClient
import asyncio
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class OllamaConfig:
    host: str = "http://localhost:11434"
    model: str = "phi3:mini"
    temperature: float = 0.3
    max_tokens: int = 1000
    stream: bool = True
    
    @classmethod
    def from_env(cls) -> "OllamaConfig":
        return cls(
            host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            model=os.getenv("OLLAMA_MODEL", "phi3:mini"),
            temperature=float(os.getenv("OLLAMA_TEMPERATURE", "0.3")),
            max_tokens=int(os.getenv("OLLAMA_MAX_TOKENS", "1000")),
            stream=os.getenv("OLLAMA_STREAM", "true").lower() == "true"
        )


class OllamaClient:
    def __init__(self, config: Optional[OllamaConfig] = None):
        self.config = config or OllamaConfig.from_env()
        self.client = AsyncClient(host=self.config.host)
        self._model_loaded = False
        
    async def ensure_model_loaded(self):
        if self._model_loaded:
            return
            
        try:
            models = await self.client.list()
            model_names = [model['name'] for model in models['models']]
            
            if self.config.model not in model_names:
                logger.info(f"Pulling model {self.config.model}...")
                await self.client.pull(self.config.model)
                
            self._model_loaded = True
            logger.info(f"Model {self.config.model} is ready")
        except Exception as e:
            logger.error(f"Failed to ensure model is loaded: {e}")
            raise
    
    async def generate(
        self, 
        prompt: str, 
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        format: Optional[str] = None
    ) -> str:
        await self.ensure_model_loaded()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        options = {
            "temperature": temperature or self.config.temperature,
            "num_predict": self.config.max_tokens,
        }
        
        try:
            response = await self.client.chat(
                model=self.config.model,
                messages=messages,
                options=options,
                format=format,
                stream=False
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        format: Optional[str] = None
    ) -> AsyncIterator[str]:
        await self.ensure_model_loaded()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        options = {
            "temperature": temperature or self.config.temperature,
            "num_predict": self.config.max_tokens,
        }
        
        try:
            stream = await self.client.chat(
                model=self.config.model,
                messages=messages,
                options=options,
                format=format,
                stream=True
            )
            
            async for chunk in stream:
                if chunk['message']['content']:
                    yield chunk['message']['content']
                    
        except Exception as e:
            logger.error(f"Error in streaming generation: {e}")
            raise
    
    async def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        response = await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            format="json"
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {response}")
            raise ValueError(f"Invalid JSON response: {e}")
    
    async def close(self):
        pass