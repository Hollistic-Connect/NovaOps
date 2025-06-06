# LangChain Integration Plan for NovaOps

This document outlines the plan for enhancing the NovaOps Brain with LangChain integration to improve reasoning capabilities and agent coordination.

## Current Architecture

The NovaOps Brain currently:
- Routes commands to specialized agents based on keywords/patterns
- Manages basic agent orchestration
- Provides a simple interface for command execution
- Handles error cases and fallbacks

## LangChain Enhancement Goals

1. **Improved Reasoning**: Enable complex multi-step reasoning for task planning
2. **Dynamic Agent Selection**: Choose agents based on context rather than keywords
3. **Memory Integration**: Maintain conversation history and context
4. **Tool Integration**: Standardized framework for agent capabilities as tools
5. **Chain Composition**: Create complex workflows spanning multiple agents

## Implementation Phases

### Phase 1: Core LangChain Setup

1. **Install Dependencies**
   ```python
   # In requirements.txt
   langchain>=0.0.267
   langchain-openai>=0.0.2
   ```

2. **Basic LLM Integration**
   ```python
   # In NovaOps/core/llm.py
   from langchain_openai import ChatOpenAI
   
   # Initialize the LLM
   llm = ChatOpenAI(
       model_name="gpt-4",
       temperature=0.1,
       openai_api_key=OPENAI_API_KEY
   )
   ```

3. **Memory Configuration**
   ```python
   # In NovaOps/core/memory.py
   from langchain.memory import ConversationBufferMemory
   
   conversation_memory = ConversationBufferMemory(
       memory_key="chat_history",
       return_messages=True
   )
   ```

### Phase 2: Agent Tools Integration

1. **Convert Agent Functions to LangChain Tools**
   ```python
   # In NovaOps/core/tools.py
   from langchain.tools import Tool
   
   def create_tool_from_agent(agent_module, function_name, description):
       """Convert an agent function to a LangChain tool"""
       func = getattr(agent_module, function_name)
       return Tool(
           name=function_name,
           func=func,
           description=description
       )
   ```

2. **Register Agent Tools**
   ```python
   # In NovaOps/core/tools.py
   from NovaOps.agents import ai_monitor, app_health, bug_tracker, task_master
   
   # AI Monitor tools
   ai_status_tool = create_tool_from_agent(
       ai_monitor, 
       "check_ai_status",
       "Check the current status of AI services (OpenAI, ANONOVA)"
   )
   
   # App Health tools
   app_health_tool = create_tool_from_agent(
       app_health,
       "check_app_health",
       "Check the health of MystiConnect application services"
   )
   
   # Additional tools...
   ```

### Phase 3: Brain Refactor with Agent Executor

1. **Setup Agent with Tools**
   ```python
   # In NovaOps/core/brain.py
   from langchain.agents import AgentExecutor, create_react_agent
   from langchain.prompts import PromptTemplate
   from NovaOps.core.tools import get_all_tools
   from NovaOps.core.llm import llm
   from NovaOps.core.memory import conversation_memory
   
   # Get all registered tools
   tools = get_all_tools()
   
   # Load the agent prompt template
   with open("NovaOps/training/prompt_templates/agent_prompt_template.md", "r") as f:
       template = f.read()
   
   # Create prompt
   prompt = PromptTemplate.from_template(template)
   
   # Create agent
   agent = create_react_agent(llm, tools, prompt)
   
   # Setup agent executor
   agent_executor = AgentExecutor(
       agent=agent,
       tools=tools,
       memory=conversation_memory,
       verbose=True,
       handle_parsing_errors=True
   )
   ```

2. **Update Command Execution**
   ```python
   # In NovaOps/core/brain.py
   
   def run_command(cmd, context=None):
       """Execute a command using the LangChain agent"""
       try:
           # Prepare context
           full_context = {
               "SYSTEM_STATUS": get_system_status(),
               "CURRENT_DATETIME": datetime.now().isoformat(),
               # Add any additional context
           }
           if context:
               full_context.update(context)
               
           # Execute the command
           result = agent_executor.invoke({
               "input": cmd,
               "context": full_context
           })
           
           return result["output"]
       except Exception as e:
           logger.error(f"Error executing command: {e}")
           return f"Error executing command: {str(e)}"
   ```

### Phase 4: Advanced Chain Composition

1. **Create Specialized Chains**
   ```python
   # In NovaOps/core/chains.py
   from langchain.chains import SequentialChain, LLMChain
   
   def create_health_check_chain():
       """Create a chain for comprehensive health checking"""
       # AI Service check
       ai_check_chain = LLMChain(
           llm=llm,
           prompt=ai_check_prompt,
           output_key="ai_status"
       )
       
       # App health check
       app_check_chain = LLMChain(
           llm=llm,
           prompt=app_check_prompt,
           output_key="app_status"
       )
       
       # Combine results
       summary_chain = LLMChain(
           llm=llm,
           prompt=summary_prompt,
           output_key="final_summary"
       )
       
       # Create sequential chain
       health_chain = SequentialChain(
           chains=[ai_check_chain, app_check_chain, summary_chain],
           input_variables=["query"],
           output_variables=["final_summary"],
           verbose=True
       )
       
       return health_chain
   ```

2. **Register Custom Chains as Tools**
   ```python
   # In NovaOps/core/tools.py
   from NovaOps.core.chains import create_health_check_chain
   
   # Create and register the chain as a tool
   health_check_chain = create_health_check_chain()
   health_check_tool = Tool(
       name="comprehensive_health_check",
       func=lambda query: health_check_chain.run(query),
       description="Run a comprehensive health check across all systems"
   )
   ```

## MystiConnect-Specific Customizations

### Custom Agent Types

1. **Customer Support Agent**
   - Specialized in answering product questions
   - Access to knowledge base and documentation
   - Ability to lookup user information

2. **Developer Assistance Agent**
   - API documentation access
   - Code example generation
   - Environment troubleshooting

### Custom Chains

1. **User Onboarding Chain**
   - Welcome message generation
   - Account setup verification
   - Tutorial recommendation

2. **Incident Response Chain**
   - Alert triage
   - Impact assessment
   - Mitigation action plan
   - Stakeholder notification

## Testing Strategy

1. **Unit Tests**
   - Test individual tools and their outputs
   - Verify memory retention
   - Check error handling

2. **Integration Tests**
   - End-to-end command processing
   - Cross-agent workflows
   - Error recovery

3. **Prompt Testing**
   - Evaluate different prompt formulations
   - Test edge cases and ambiguous requests
   - Measure reasoning quality

## Performance Considerations

1. **Caching**
   - Implement LLM response caching
   - Cache frequent tool results
   - Store common reasoning paths

2. **Batching**
   - Batch similar requests when possible
   - Optimize token usage

3. **Cost Management**
   - Monitor token usage
   - Implement budget controls
   - Optimize prompt length

## Deployment Plan

1. **Development Environment**
   - Implement changes in isolated environment
   - Use test accounts and sandboxed APIs

2. **Staging Deployment**
   - A/B test with a subset of commands
   - Compare performance metrics with baseline

3. **Production Rollout**
   - Gradual feature flag enablement
   - Monitoring for errors and performance
   - Feedback collection mechanism 