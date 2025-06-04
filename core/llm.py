"""
NovaOps LLM Module

This module provides a standardized interface to language models (LLMs).
Currently supports OpenAI's GPT models, with room to add more providers.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional, Union

# Configure logging
logger = logging.getLogger('novaops.core.llm')

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
    logger.info("OpenAI SDK available")
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI SDK not installed. Run: pip install openai")

try:
    from langchain_openai import ChatOpenAI
    from langchain.schema import AIMessage, HumanMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
    logger.info("LangChain available")
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logger.warning("LangChain not installed. Run: pip install langchain langchain-openai")

class LLMManager:
    """Manages interactions with language models"""
    
    def __init__(self, api_key=None, model="gpt-4"):
        """Initialize the LLM manager
        
        Args:
            api_key: OpenAI API key (defaults to env var OPENAI_API_KEY)
            model: Model to use (default: gpt-4)
        """
        # Set API key from args or environment
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        if not self.api_key:
            logger.warning("No OpenAI API key provided. Set OPENAI_API_KEY env var or pass to constructor")
        
        # Set default model
        self.model = model
        
        # Initialize clients if available
        self.openai_client = None
        self.langchain_client = None
        
        if OPENAI_AVAILABLE and self.api_key:
            self.openai_client = OpenAI(api_key=self.api_key)
            logger.info(f"Initialized OpenAI client with model {self.model}")
            
        if LANGCHAIN_AVAILABLE and self.api_key:
            self.langchain_client = ChatOpenAI(openai_api_key=self.api_key, model=self.model)
            logger.info("Initialized LangChain client")
    
    def complete(self, prompt: str, 
                 system_prompt: str = "You are NovaOps, an AI assistant for infrastructure management.",
                 max_tokens: int = 500) -> str:
        """Generate a completion for the given prompt
        
        Args:
            prompt: The user prompt to complete
            system_prompt: System instructions
            max_tokens: Maximum tokens in the response
            
        Returns:
            Generated text as a string
        """
        if not self.openai_client:
            logger.error("OpenAI client not available")
            return "Error: OpenAI client not available"
        
        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return f"Error: {str(e)}"
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """Handle a chat conversation with history
        
        Args:
            messages: List of message dicts with role and content keys
            
        Returns:
            Model response as a string
        """
        if not self.openai_client:
            logger.error("OpenAI client not available")
            return "Error: OpenAI client not available"
        
        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return f"Error: {str(e)}"
    
    def get_langchain_llm(self):
        """Get the LangChain LLM object for use with agents
        
        Returns:
            LangChain ChatOpenAI instance or None if not available
        """
        return self.langchain_client
    
    def get_embedding(self, text: str) -> List[float]:
        """Get embeddings for text
        
        Args:
            text: Text to embed
            
        Returns:
            List of embedding values
        """
        if not self.openai_client:
            logger.error("OpenAI client not available")
            return []
        
        try:
            response = self.openai_client.embeddings.create(
                model="text-embedding-ada-002",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"OpenAI Embedding API error: {str(e)}")
            return []

# Create a global LLM instance
gpt = LLMManager()

def complete(prompt: str, system_prompt: str = None, max_tokens: int = 500) -> str:
    """Generate a completion using the global LLM instance"""
    return gpt.complete(prompt, system_prompt, max_tokens)

def chat(messages: List[Dict[str, str]]) -> str:
    """Chat using the global LLM instance"""
    return gpt.chat(messages)

def get_langchain_llm():
    """Get the LangChain LLM from the global instance"""
    return gpt.get_langchain_llm()

def get_embedding(text: str) -> List[float]:
    """Get embeddings using the global LLM instance"""
    return gpt.get_embedding(text) 