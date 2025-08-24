
import asyncio
from typing import Any, Dict, List, Optional, Type, TypeVar, Union
from dataclasses import dataclass
import litellm
from mcp_agent.workflows.llm.augmented_llm import AugmentedLLM, RequestParams
from mcp_agent.agents.agent import Agent
from mcp_agent.workflows.llm.augmented_llm import Message
from pydantic import BaseModel
import instructor

T = TypeVar("T", bound=BaseModel)

@dataclass
class LiteLLMConfig:
    """Configuration for LiteLLM"""
    base_url: str = "http://ec2-98-86-51-242.compute-1.amazonaws.com:7177"
    api_key: str = "sk-123123123"
    default_model: str = "claude-3-5-sonnet-20241022"

class LiteLLMAugmentedLLM(AugmentedLLM):
    """LiteLLM-based implementation of AugmentedLLM for mcp-agent"""
    
    def __init__(self, agent: Agent, config: Optional[LiteLLMConfig] = None):
        super().__init__(agent)
        self.config = config or LiteLLMConfig()
        
        # Configure LiteLLM
        litellm.api_base = self.config.base_url
        litellm.api_key = self.config.api_key
        
        # Set up instructor for structured generation
        self.instructor_client = instructor.from_litellm(litellm.completion)
    
    async def generate(
        self,
        message: Union[str, List[Message]],
        request_params: Optional[RequestParams] = None,
    ) -> List[Message]:
        """Generate response using LiteLLM"""
        
        # Set default parameters
        params = request_params or RequestParams()
        model = params.model or self.config.default_model
        
        # Convert message to proper format
        if isinstance(message, str):
            messages = [{"role": "user", "content": message}]
        else:
            messages = [{"role": msg.role, "content": msg.content} for msg in message]
        
        # Add conversation history if requested
        if params.use_history and params.history:
            history_messages = []
            for hist_msg in params.history:
                history_messages.append({
                    "role": hist_msg["role"], 
                    "content": hist_msg["content"]
                })
            messages = history_messages + messages
        
        # Get available tools from the agent
        tools = []
        if self.agent:
            try:
                tools_result = await self.agent.list_tools()
                if tools_result and hasattr(tools_result, 'tools'):
                    for tool in tools_result.tools:
                        tool_def = {
                            "type": "function",
                            "function": {
                                "name": tool.name,
                                "description": tool.description,
                            }
                        }
                        if hasattr(tool, 'inputSchema') and tool.inputSchema:
                            tool_def["function"]["parameters"] = tool.inputSchema
                        tools.append(tool_def)
            except Exception as e:
                print(f"Warning: Could not get tools from agent: {e}")
        
        # Prepare LiteLLM arguments
        llm_args = {
            "model": model,
            "messages": messages,
            "max_tokens": params.max_tokens or 4000,
            "temperature": params.temperature or 0.7,
        }
        
        if tools:
            llm_args["tools"] = tools
            llm_args["tool_choice"] = "auto"
        
        try:
            # Make the API call
            response = await asyncio.to_thread(litellm.completion, **llm_args)
            
            # Handle tool calls if present
            response_message = response.choices[0].message
            result_messages = []
            
            # Add the assistant's response
            result_messages.append(Message(
                role="assistant",
                content=response_message.content or ""
            ))
            
            # Handle tool calls
            if hasattr(response_message, 'tool_calls') and response_message.tool_calls:
                for tool_call in response_message.tool_calls:
                    try:
                        # Execute the tool call through the agent
                        tool_result = await self.agent.call_tool(
                            tool_call.function.name,
                            tool_call.function.arguments
                        )
                        
                        # Add tool result to messages
                        result_messages.append(Message(
                            role="tool",
                            content=str(tool_result)
                        ))
                        
                    except Exception as e:
                        result_messages.append(Message(
                            role="tool",
                            content=f"Error executing tool {tool_call.function.name}: {str(e)}"
                        ))
                
                # If we had tool calls, make another API call to get the final response
                if response_message.tool_calls:
                    # Update messages with tool results
                    updated_messages = messages + [
                        {"role": "assistant", "content": response_message.content or "", "tool_calls": response_message.tool_calls}
                    ]
                    for msg in result_messages[1:]:  # Skip the first assistant message
                        if msg.role == "tool":
                            updated_messages.append({"role": "tool", "content": msg.content})
                    
                    # Make follow-up call
                    follow_up_args = llm_args.copy()
                    follow_up_args["messages"] = updated_messages
                    
                    follow_up_response = await asyncio.to_thread(litellm.completion, **follow_up_args)
                    final_message = follow_up_response.choices[0].message
                    
                    result_messages = [Message(
                        role="assistant",
                        content=final_message.content or ""
                    )]
            
            return result_messages
            
        except Exception as e:
            print(f"Error in LiteLLM generation: {e}")
            return [Message(role="assistant", content=f"Error: {str(e)}")]
    
    async def generate_str(
        self,
        message: Union[str, List[Message]],
        request_params: Optional[RequestParams] = None,
    ) -> str:
        """Generate string response"""
        messages = await self.generate(message, request_params)
        return messages[-1].content if messages else ""
    
    async def generate_structured(
        self,
        message: Union[str, List[Message]],
        response_model: Type[T],
        request_params: Optional[RequestParams] = None,
    ) -> T:
        """Generate structured response using instructor"""
        
        # Set default parameters
        params = request_params or RequestParams()
        model = params.model or self.config.default_model
        
        # Convert message to proper format
        if isinstance(message, str):
            messages = [{"role": "user", "content": message}]
        else:
            messages = [{"role": msg.role, "content": msg.content} for msg in message]
        
        # Add conversation history if requested
        if params.use_history and params.history:
            history_messages = []
            for hist_msg in params.history:
                history_messages.append({
                    "role": hist_msg["role"], 
                    "content": hist_msg["content"]
                })
            messages = history_messages + messages
        
        try:
            # Use instructor for structured generation
            response = await asyncio.to_thread(
                self.instructor_client.chat.completions.create,
                model=model,
                response_model=response_model,
                messages=messages,
                max_tokens=params.max_tokens or 4000,
                temperature=params.temperature or 0.7,
            )
            return response
            
        except Exception as e:
            print(f"Error in structured generation: {e}")
            raise

