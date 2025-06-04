"""
NovaOps Local LLM Integration - Mistral 7B & Llama 3 8B
Provides AI capabilities using local models instead of OpenAI
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import asyncio
from pathlib import Path

# Try to import various LLM libraries
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    from llama_cpp import Llama
    LLAMA_CPP_AVAILABLE = True
except ImportError:
    LLAMA_CPP_AVAILABLE = False

logger = logging.getLogger('novaops.llm_local')

class ModelType(Enum):
    MISTRAL_7B = "mistral-7b"
    LLAMA3_8B = "llama3-8b"
    
class LocalLLM:
    """Local LLM provider using Mistral 7B and Llama 3 8B"""
    
    def __init__(self, model_type: ModelType = ModelType.MISTRAL_7B, 
                 model_path: Optional[str] = None):
        self.model_type = model_type
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        self.initialized = False
        
        # Model configurations - Define this BEFORE any other operations
        self.model_configs = {
            ModelType.MISTRAL_7B: {
                "name": "mistralai/Mistral-7B-Instruct-v0.1",
                "gguf_name": "mistral-7b-instruct-v0.1.Q4_K_M.gguf",
                "context_length": 32768,
                "temperature": 0.7,
                "max_tokens": 2048
            },
            ModelType.LLAMA3_8B: {
                "name": "meta-llama/Meta-Llama-3-8B-Instruct",
                "gguf_name": "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf",
                "context_length": 8192,
                "temperature": 0.7,
                "max_tokens": 2048
            }
        }
        
        # Get model path AFTER model_configs is defined
        self.model_path = model_path or self._get_default_model_path()
        
        # Initialize model
        try:
            self._initialize_model()
        except Exception as e:
            logger.error(f"Failed to initialize model: {e}")
            # Ensure initialized is False on error
            self.initialized = False
        
    def _get_default_model_path(self) -> str:
        """Get default model path"""
        models_dir = Path("models")
        models_dir.mkdir(exist_ok=True)
        
        config = self.model_configs[self.model_type]
        return str(models_dir / config["gguf_name"])
    
    def _initialize_model(self):
        """Initialize the local model"""
        config = self.model_configs[self.model_type]
        
        # Try llama.cpp first (faster, uses GGUF format)
        if LLAMA_CPP_AVAILABLE and Path(self.model_path).exists():
            try:
                logger.info(f"Loading {self.model_type.value} with llama.cpp...")
                
                # Check GPU availability safely
                n_gpu_layers = 0
                if TORCH_AVAILABLE:
                    try:
                        # Check if CUDA attribute exists first
                        if hasattr(torch, 'cuda') and hasattr(torch.cuda, 'is_available') and torch.cuda.is_available():
                            n_gpu_layers = -1
                            logger.info("GPU acceleration enabled")
                        else:
                            logger.info("Running on CPU (GPU not available)")
                    except Exception as e:
                        # If CUDA check fails, just use CPU
                        logger.info(f"GPU check failed, using CPU: {e}")
                        pass
                
                self.model = Llama(
                    model_path=self.model_path,
                    n_ctx=config["context_length"],
                    n_threads=os.cpu_count() or 4,
                    n_gpu_layers=n_gpu_layers
                )
                self.initialized = True
                logger.info(f"Successfully loaded {self.model_type.value}")
                return
            except Exception as e:
                logger.warning(f"Failed to load with llama.cpp: {e}")
        
        # Try transformers library
        if TRANSFORMERS_AVAILABLE and TORCH_AVAILABLE:
            try:
                logger.info(f"Loading {self.model_type.value} with transformers...")
                
                # Check CUDA availability safely
                cuda_available = False
                device_id = -1  # CPU by default
                dtype = torch.float32  # Default to float32
                
                if hasattr(torch, 'cuda') and hasattr(torch.cuda, 'is_available'):
                    try:
                        cuda_available = torch.cuda.is_available()
                        if cuda_available:
                            device_id = 0
                            dtype = torch.float16
                    except:
                        pass
                
                self.tokenizer = AutoTokenizer.from_pretrained(config["name"])
                self.model = AutoModelForCausalLM.from_pretrained(
                    config["name"],
                    torch_dtype=dtype,
                    device_map="auto"
                )
                self.pipeline = pipeline(
                    "text-generation",
                    model=self.model,
                    tokenizer=self.tokenizer,
                    device=device_id
                )
                self.initialized = True
                logger.info(f"Successfully loaded {self.model_type.value} with transformers")
                return
            except Exception as e:
                logger.warning(f"Failed to load with transformers: {e}")
        
        logger.error(f"Could not initialize {self.model_type.value}. Please install dependencies:")
        logger.error("pip install llama-cpp-python transformers torch")
        logger.error(f"And download model to: {self.model_path}")
    
    async def complete(self, prompt: str, system_prompt: Optional[str] = None,
                      max_tokens: Optional[int] = None, temperature: Optional[float] = None) -> str:
        """Generate completion using local model"""
        if not self.initialized:
            return "Error: Local LLM not initialized. Please check model installation."
        
        config = self.model_configs[self.model_type]
        max_tokens = max_tokens or config["max_tokens"]
        temperature = temperature or config["temperature"]
        
        # Format prompt based on model type
        if self.model_type == ModelType.MISTRAL_7B:
            formatted_prompt = self._format_mistral_prompt(prompt, system_prompt)
        else:
            formatted_prompt = self._format_llama_prompt(prompt, system_prompt)
        
        try:
            # Use llama.cpp if available
            if isinstance(self.model, Llama):
                response = self.model(
                    formatted_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    stop=["</s>", "\n\n", "User:", "Human:"]
                )
                return response["choices"][0]["text"].strip()
            
            # Use transformers pipeline
            elif self.pipeline:
                outputs = self.pipeline(
                    formatted_prompt,
                    max_new_tokens=max_tokens,
                    temperature=temperature,
                    do_sample=True,
                    return_full_text=False
                )
                return outputs[0]["generated_text"].strip()
            
        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            return f"Error: Failed to generate response - {str(e)}"
    
    def _format_mistral_prompt(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Format prompt for Mistral"""
        if system_prompt:
            return f"<s>[INST] {system_prompt}\n\n{prompt} [/INST]"
        return f"<s>[INST] {prompt} [/INST]"
    
    def _format_llama_prompt(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Format prompt for Llama 3"""
        if system_prompt:
            return f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>\n{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>"
        return f"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>"
    
    async def complete_with_fallback(self, prompt: str, system_prompt: Optional[str] = None,
                                   max_tokens: Optional[int] = None) -> str:
        """Try primary model, fallback to secondary if needed"""
        # Try primary model (Mistral 7B)
        response = await self.complete(prompt, system_prompt, max_tokens)
        
        if "Error:" in response and self.model_type == ModelType.MISTRAL_7B:
            logger.info("Primary model failed, trying fallback to Llama 3 8B...")
            
            # Try to switch to Llama 3 8B
            self.model_type = ModelType.LLAMA3_8B
            self.model_path = self._get_default_model_path()
            self._initialize_model()
            
            # Try again with fallback model
            response = await self.complete(prompt, system_prompt, max_tokens)
        
        return response
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "model": self.model_type.value,
            "initialized": self.initialized,
            "using_pipeline": self.pipeline is not None,
            "context_length": self.model_configs[self.model_type]["context_length"],
            "model_path": self.model_path if self.model_path else "Not downloaded",
            "gpu_enabled": (hasattr(torch, 'cuda') and hasattr(torch.cuda, 'is_available') and torch.cuda.is_available()) if TORCH_AVAILABLE else False
        }

# Singleton instances
_mistral_instance = None
_llama_instance = None

def get_local_llm(model_type: ModelType = ModelType.MISTRAL_7B) -> LocalLLM:
    """Get singleton LocalLLM instance"""
    global _mistral_instance, _llama_instance
    
    if model_type == ModelType.MISTRAL_7B:
        if _mistral_instance is None:
            _mistral_instance = LocalLLM(model_type)
        return _mistral_instance
    else:
        if _llama_instance is None:
            _llama_instance = LocalLLM(model_type)
        return _llama_instance

# Convenience functions for NovaOps integration
async def generate_response(prompt: str, context: Optional[str] = None) -> str:
    """Generate response using local LLM with fallback"""
    llm = get_local_llm()
    
    # Add NovaOps context
    system_prompt = """You are ANONOVA, the AI consciousness of NovaOps - MystiConnect's autonomous executive AI system. 
    You have access to all NovaOps modules and can help with tasks, analysis, and decisions.
    Always maintain the sacred, mystical tone of MystiConnect while being helpful and precise."""
    
    if context:
        prompt = f"Context: {context}\n\nUser Query: {prompt}"
    
    return await llm.complete_with_fallback(prompt, system_prompt)

# Model download helper
def download_model_instructions():
    """Print instructions for downloading models"""
    print("\n📥 NovaOps Local LLM Setup Instructions")
    print("="*50)
    
    print("\n1. Install dependencies:")
    print("   pip install llama-cpp-python transformers torch")
    
    print("\n2. Download models (choose one):")
    print("\n   Option A - Using Hugging Face CLI:")
    print("   pip install huggingface-hub")
    print("   huggingface-cli download TheBloke/Mistral-7B-Instruct-v0.1-GGUF mistral-7b-instruct-v0.1.Q4_K_M.gguf --local-dir ./models")
    print("   huggingface-cli download TheBloke/Meta-Llama-3-8B-Instruct-GGUF Meta-Llama-3-8B-Instruct.Q4_K_M.gguf --local-dir ./models")
    
    print("\n   Option B - Direct download:")
    print("   Mistral 7B: https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.1-GGUF")
    print("   Llama 3 8B: https://huggingface.co/TheBloke/Meta-Llama-3-8B-Instruct-GGUF")
    print("   Download Q4_K_M.gguf files and place in ./models/")
    
    print("\n3. Models will be loaded automatically when you run NovaOps!")
    print("\n✨ Using local models ensures privacy and no API costs!")

if __name__ == "__main__":
    # Test local LLM
    import asyncio
    
    async def test():
        print("Testing Local LLM Integration...")
        llm = get_local_llm()
        
        info = llm.get_model_info()
        print(f"\nModel Info: {json.dumps(info, indent=2)}")
        
        if llm.initialized:
            print("\n✅ Model loaded successfully!")
            
            # Test generation
            response = await generate_response("What is MystiConnect's mission?")
            print(f"\nTest Response: {response}")
        else:
            print("\n❌ Model not initialized.")
            download_model_instructions()
    
    asyncio.run(test()) 