"""
NovaOps Tools Registry

This module manages the registration and discovery of tools from all agents.
Tools are functions that can be called by the LLM-based brain or directly.
"""

import os
import sys
import inspect
import logging
import importlib
from typing import Dict, Any, List, Optional, Callable, Union

# Configure logging
logger = logging.getLogger('novaops.core.tools')

class ToolRegistry:
    """Registry for NovaOps tools"""
    
    def __init__(self):
        """Initialize the tool registry"""
        self.tools = {}
        self.agents = {}
        self.langchain_tools = []
    
    def register_tool(self, name: str, func: Callable, description: str = None, 
                      agent: str = None, parameters: List[Dict] = None):
        """Register a tool with the registry
        
        Args:
            name: Name of the tool (should be unique)
            func: Function that implements the tool
            description: Human-readable description of what the tool does
            agent: Name of the agent that owns this tool
            parameters: List of parameter specs for the tool
        """
        if not description:
            # Extract description from function docstring if available
            description = inspect.getdoc(func) or f"Tool: {name}"
        
        tool_info = {
            "name": name,
            "function": func,
            "description": description,
            "agent": agent,
            "parameters": parameters or []
        }
        
        self.tools[name] = tool_info
        logger.debug(f"Registered tool: {name}")
        
        # Add to agent's tools if specified
        if agent:
            if agent not in self.agents:
                self.agents[agent] = []
            self.agents[agent].append(name)
    
    def register_langchain_tool(self, tool):
        """Register a LangChain tool with the registry
        
        Args:
            tool: LangChain tool object
        """
        self.langchain_tools.append(tool)
        
        # Also register in our standard registry
        name = getattr(tool, "name", f"langchain_tool_{len(self.langchain_tools)}")
        func = getattr(tool, "_run", None) or getattr(tool, "run", None)
        
        if func:
            self.register_tool(
                name=name,
                func=func,
                description=getattr(tool, "description", None),
                agent="langchain"
            )
    
    def get_tool(self, name: str) -> Optional[Callable]:
        """Get a tool function by name
        
        Args:
            name: Name of the tool to retrieve
            
        Returns:
            Tool function or None if not found
        """
        tool_info = self.tools.get(name)
        if tool_info:
            return tool_info["function"]
        return None
    
    def get_tool_info(self, name: str) -> Optional[Dict[str, Any]]:
        """Get info about a tool by name
        
        Args:
            name: Name of the tool to retrieve
            
        Returns:
            Tool info dict or None if not found
        """
        return self.tools.get(name)
    
    def list_tools(self) -> List[str]:
        """List all registered tool names
        
        Returns:
            List of tool names
        """
        return list(self.tools.keys())
    
    def get_agent_tools(self, agent: str) -> List[str]:
        """Get tools registered by a specific agent
        
        Args:
            agent: Name of the agent
            
        Returns:
            List of tool names
        """
        return self.agents.get(agent, [])
    
    def get_langchain_tools(self) -> List[Any]:
        """Get all registered LangChain tools
        
        Returns:
            List of LangChain tool objects
        """
        return self.langchain_tools
    
    def execute_tool(self, name: str, *args, **kwargs) -> Any:
        """Execute a tool by name with provided arguments
        
        Args:
            name: Name of the tool to execute
            *args: Positional arguments to pass to the tool
            **kwargs: Keyword arguments to pass to the tool
            
        Returns:
            Result of the tool execution or None if tool not found
        """
        tool_func = self.get_tool(name)
        if not tool_func:
            logger.error(f"Tool not found: {name}")
            return None
        
        try:
            logger.debug(f"Executing tool: {name}")
            return tool_func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error executing tool {name}: {str(e)}")
            return {"error": str(e)}

# Create global registry
toolset = ToolRegistry()

def register_tool(name: str, func: Callable, description: str = None, 
                  agent: str = None, parameters: List[Dict] = None):
    """Register a tool with the global registry"""
    toolset.register_tool(name, func, description, agent, parameters)

def get_tool(name: str) -> Optional[Callable]:
    """Get a tool from the global registry"""
    return toolset.get_tool(name)

def execute_tool(name: str, *args, **kwargs) -> Any:
    """Execute a tool from the global registry"""
    return toolset.execute_tool(name, *args, **kwargs)

def list_tools() -> List[str]:
    """List all registered tools"""
    return toolset.list_tools()

def get_langchain_tools() -> List[Any]:
    """Get all registered LangChain tools"""
    return toolset.get_langchain_tools() 