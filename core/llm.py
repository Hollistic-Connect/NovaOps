"""
NovaOps LLM Module

This module provides a standardized interface to language models (LLMs).
Currently uses Mistral 7B as the default model.
"""

import os
import json
import logging
import asyncio
import time
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime, timedelta
from pathlib import Path
import aiofiles
import gzip
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod

# Configure logging
logger = logging.getLogger('novaops.core.llm')

# Try to import Mistral
try:
    from llama_cpp import Llama
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    MISTRAL_AVAILABLE = True
    logger.info("Mistral (llama.cpp) available")
except ImportError:
    MISTRAL_AVAILABLE = False
    logger.warning("Transformers or torch not installed. Run: pip install transformers torch")

# Optional OpenAI support
try:
    from openai import OpenAI, AsyncOpenAI
    OPENAI_AVAILABLE = True
    logger.info("OpenAI SDK available")
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI SDK not installed")

# Optional LangChain support
try:
    from langchain_openai import ChatOpenAI
    from langchain.schema import AIMessage, HumanMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
    logger.info("LangChain available")
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logger.warning("LangChain not installed")

# Optional advanced retry support
try:
    from tenacity import retry, stop_after_attempt, wait_exponential, RetryError
    TENACITY_AVAILABLE = True
except ImportError:
    TENACITY_AVAILABLE = False

# Helper fallback retry (sync & async) when tenacity is unavailable
def _basic_retry_sync(fn: Callable, *args, **kwargs):
    """Basic 3-attempt sync retry with exponential back-off if tenacity is missing"""
    delay = 1.0
    for attempt in range(3):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            if attempt == 2:
                raise
            logger.warning(f"Retryable error: {exc}. Retrying in {delay}s (attempt {attempt+2}/3)…")
            time.sleep(delay)
            delay *= 2

async def _basic_retry_async(fn: Callable, *args, **kwargs):
    """Basic 3-attempt async retry with exponential back-off if tenacity is missing"""
    delay = 1.0
    for attempt in range(3):
        try:
            return await fn(*args, **kwargs)
        except Exception as exc:
            if attempt == 2:
                raise
            logger.warning(f"Async retryable error: {exc}. Retrying in {delay}s (attempt {attempt+2}/3)…")
            await asyncio.sleep(delay)
            delay *= 2

class LLMInterface(ABC):
    """Abstract interface for language models"""
    
    @abstractmethod
    async def generate_text(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate text from a prompt"""
        pass
    
    @abstractmethod
    async def get_embedding(self, text: str) -> List[float]:
        """Get embeddings for text"""
        pass
    
    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]]) -> str:
        """Handle a chat conversation"""
        pass

class LLMManager(LLMInterface):
    """Manages interactions with language models"""
    
    def __init__(self, model_name="mistralai/Mistral-7B-v0.1"):
        """Initialize the LLM manager
        
        Args:
            model_name: Hugging Face model name (default: Mistral-7B)
        """
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        
        # Initialize Mistral
        if MISTRAL_AVAILABLE:
            try:
                logger.info("Loading Mistral 7B model and tokenizer...")
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float16,
                    device_map="auto"
                )
                logger.info("✅ Mistral 7B initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Mistral: {e}")
                self.model = None
                self.tokenizer = None
        
        # Initialize OpenAI as fallback
        self.openai = None
        if OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
            try:
                self.openai = AsyncOpenAI()
                logger.info("✅ OpenAI available as fallback")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI: {e}")
    
    async def generate_text(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate text from a prompt"""
        if not self.model or not self.tokenizer:
            logger.error("Mistral model not available")
            return "Error: Mistral model not available"
        
        try:
            # Tokenize
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = inputs.to(self.model.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_tokens,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.95
                )
            
            # Decode and clean up response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            response = response[len(prompt):].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Mistral generation error: {str(e)}")
            return f"Error: {str(e)}"
    
    async def chat(self, messages: List[Dict[str, str]]) -> str:
        """Handle a chat conversation with history"""
        if not self.model or not self.tokenizer:
            logger.error("Mistral model not available")
            return "Error: Mistral model not available"
        
        try:
            # Format chat history
            prompt = ""
            for msg in messages:
                role = msg["role"]
                content = msg["content"]
                if role == "system":
                    prompt += f"{content}\n\n"
                elif role == "user":
                    prompt += f"User: {content}\n\n"
                elif role == "assistant":
                    prompt += f"Assistant: {content}\n\n"
            
            prompt += "Assistant:"
            
            # Tokenize
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = inputs.to(self.model.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=500,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.95
                )
            
            # Decode and clean up response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            response = response[len(prompt):].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Mistral chat error: {str(e)}")
            return f"Error: {str(e)}"
    
    async def get_embedding(self, text: str) -> List[float]:
        """Get embeddings for text using model's last hidden state"""
        if not self.model or not self.tokenizer:
            logger.error("Mistral model not available")
            return []
        
        try:
            # Tokenize
            inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True)
            inputs = inputs.to(self.model.device)
            
            # Get embeddings from last hidden state
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
                # Use mean of last hidden state as embedding
                embeddings = outputs.hidden_states[-1].mean(dim=1)
            
            return embeddings[0].cpu().tolist()
            
        except Exception as e:
            logger.error(f"Mistral embedding error: {str(e)}")
            return []

# Create a global LLM instance
llm = LLMManager()

def get_llm_interface() -> LLMInterface:
    """Get the global LLM instance"""
    return llm

async def generate_text(prompt: str, max_tokens: int = 500) -> str:
    """Generate text using the global LLM instance"""
    return await llm.generate_text(prompt, max_tokens)

async def chat(messages: List[Dict[str, str]]) -> str:
    """Chat using the global LLM instance"""
    return await llm.chat(messages)

async def get_embedding(text: str) -> List[float]:
    """Get embeddings using the global LLM instance"""
    return await llm.get_embedding(text)

# Export key components
__all__ = [
    'LLMManager',
    'get_llm_interface'
]