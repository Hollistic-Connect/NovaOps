"""
NovaOps LLM Module

This module provides a standardized interface to language models (LLMs).
Currently uses Mistral 7B as the default model.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional, Union

# Configure logging
logger = logging.getLogger('novaops.core.llm')

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    MISTRAL_AVAILABLE = True
    logger.info("Transformers and torch available")
except ImportError:
    MISTRAL_AVAILABLE = False
    logger.warning("Transformers or torch not installed. Run: pip install transformers torch")

class LLMManager:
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
        if not self.model or not self.tokenizer:
            logger.error("Mistral model not available")
            return "Error: Mistral model not available"
        
        try:
            # Format prompt with system message
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nAssistant:"
            
            # Tokenize
            inputs = self.tokenizer(full_prompt, return_tensors="pt")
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
            response = response[len(full_prompt):].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Mistral generation error: {str(e)}")
            return f"Error: {str(e)}"
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """Handle a chat conversation with history
        
        Args:
            messages: List of message dicts with role and content keys
            
        Returns:
            Model response as a string
        """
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
    
    def get_embedding(self, text: str) -> List[float]:
        """Get embeddings for text using model's last hidden state
        
        Args:
            text: Text to embed
            
        Returns:
            List of embedding values
        """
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

def complete(prompt: str, system_prompt: str = None, max_tokens: int = 500) -> str:
    """Generate a completion using the global LLM instance"""
    return llm.complete(prompt, system_prompt, max_tokens)

def chat(messages: List[Dict[str, str]]) -> str:
    """Chat using the global LLM instance"""
    return llm.chat(messages)

def get_embedding(text: str) -> List[float]:
    """Get embeddings using the global LLM instance"""
    return llm.get_embedding(text) 