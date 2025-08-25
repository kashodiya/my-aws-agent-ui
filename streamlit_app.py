

import streamlit as st
import asyncio
import os
import yaml
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv

from mcp_agent.app import MCPApp
from mcp_agent.agents.agent import Agent
from mcp_agent.workflows.llm.augmented_llm import RequestParams
from litellm_augmented_llm import LiteLLMAugmentedLLM, LiteLLMConfig
from mcp import ListToolsResult

# Load environment variables
load_dotenv()


@dataclass
class AgentState:
    """Container for agent and its associated LLM"""
    agent: Agent
    llm: Optional[LiteLLMAugmentedLLM] = None


def load_config():
    """Load configuration from files and environment variables"""
    # Load secrets from YAML file
    secrets_path = "mcp_agent.secrets.yaml"
    if os.path.exists(secrets_path):
        with open(secrets_path, 'r') as f:
            secrets = yaml.safe_load(f)
    else:
        secrets = {}
    
    # Get LiteLLM config from secrets file or environment variables
    litellm_config = secrets.get('litellm', {})
    
    config = {
        'base_url': litellm_config.get('base_url') or os.getenv('LITELLM_BASE_URL'),
        'api_key': litellm_config.get('api_key') or os.getenv('LITELLM_API_KEY'),
        'default_model': litellm_config.get('default_model') or os.getenv('LITELLM_MODEL')
    }
    
    # Validate required configuration
    missing_config = []
    if not config['base_url']:
        missing_config.append('LITELLM_BASE_URL')
    if not config['api_key']:
        missing_config.append('LITELLM_API_KEY')
    if not config['default_model']:
        missing_config.append('LITELLM_MODEL')
    
    if missing_config:
        raise ValueError(f"Missing required configuration: {', '.join(missing_config)}. Please check your .env file or mcp_agent.secrets.yaml")
    
    return config

async def get_agent_state(key: str) -> AgentState:
    """Get or create agent state for AWS MCP agent"""
    print(f"DEBUG: get_agent_state called with key: {key}")
    
    if key not in st.session_state:
        print("DEBUG: Creating new agent state")
        
        # Load configuration
        config_data = load_config()
        print(f"DEBUG: Loaded config: {config_data}")
        
        # Create new agent with AWS MCP server
        print("DEBUG: Creating Agent with AWS MCP server")
        agent = Agent(
            name="aws_agent",
            instruction="""You are an AWS expert assistant with access to AWS APIs through the AWS MCP server.
            You can help users with:
            - AWS service information and documentation
            - AWS CLI commands and operations
            - Infrastructure management
            - Best practices and recommendations
            - Troubleshooting AWS issues
            
            Always provide helpful, accurate information and use the available AWS tools when needed to get real-time information.""",
            server_names=["awslabs.aws-api-mcp-server"],
            connection_persistence=False,
        )
        print("DEBUG: Agent created successfully")
        
        # Initialize the agent
        print("DEBUG: Initializing agent...")
        await agent.initialize()
        print("DEBUG: Agent initialized successfully")
        
        # Create LiteLLM configuration from loaded config
        print("DEBUG: Creating LiteLLM configuration")
        config = LiteLLMConfig(
            base_url=config_data['base_url'],
            api_key=config_data['api_key'],
            default_model=config_data['default_model']
        )
        print(f"DEBUG: LiteLLM config created: {config}")
        
        # Attach LiteLLM
        print("DEBUG: Creating LiteLLMAugmentedLLM")
        llm = LiteLLMAugmentedLLM(agent, config)
        print("DEBUG: LiteLLMAugmentedLLM created successfully")
        
        state = AgentState(agent=agent, llm=llm)
        st.session_state[key] = state
        print("DEBUG: Agent state stored in session")
    else:
        print("DEBUG: Using existing agent state from session")
        state = st.session_state[key]
    
    print(f"DEBUG: Returning agent state: {state}")
    return state


def format_list_tools_result(list_tools_result: ListToolsResult) -> str:
    """Format tools list for display"""
    print(f"DEBUG: format_list_tools_result called with: {list_tools_result}")
    
    if not list_tools_result or not hasattr(list_tools_result, 'tools'):
        print("DEBUG: No tools available")
        return "No tools available"
    
    print(f"DEBUG: Found {len(list_tools_result.tools)} tools")
    result = ""
    for tool in list_tools_result.tools:
        print(f"DEBUG: Tool - {tool.name}: {tool.description}")
        result += f"- **{tool.name}**: {tool.description}\n\n"
    
    print(f"DEBUG: Formatted tools result: {result[:100]}...")
    return result


async def main():
    """Main Streamlit application"""
    print("DEBUG: Starting main() function")
    
    # Initialize MCP app with config file
    print("DEBUG: Creating MCPApp")
    app = MCPApp(settings="mcp_agent.config.yaml")
    print("DEBUG: Initializing MCPApp")
    await app.initialize()
    print("DEBUG: MCPApp initialized successfully")
    
    # Set up the page
    st.set_page_config(
        page_title="AWS MCP Agent Chatbot",
        page_icon="☁️",
        layout="wide"
    )
    
    st.title("☁️ AWS MCP Agent Chatbot")
    st.caption("🚀 Real AWS MCP Agent with live AWS API integration")
    
    # Get agent state
    try:
        print("DEBUG: Getting agent state")
        state = await get_agent_state("aws_agent")
        print(f"DEBUG: Agent state retrieved: {state}")
        
        # Get and display available tools
        print("DEBUG: Listing tools from agent")
        tools = await state.agent.list_tools()
        print(f"DEBUG: Tools retrieved: {tools}")
        tools_str = format_list_tools_result(tools)
        print(f"DEBUG: Tools formatted for display")
        
        with st.expander("🛠️ Available AWS Tools", expanded=False):
            st.markdown(tools_str)
        
        # Display model information
        with st.sidebar:
            st.header("🤖 Model Configuration")
            st.info(f"**Model**: {state.llm.config.default_model}")
            st.info(f"**Base URL**: {state.llm.config.base_url}")
            st.success("✅ AWS MCP Server Connected")
            st.success("✅ LiteLLM Connected")
            
            st.header("💡 Example Queries")
            st.markdown("""
            Try asking:
            - "What AWS services are available for machine learning?"
            - "How do I create an S3 bucket?"
            - "What are the best practices for EC2 security?"
            - "Show me information about AWS Lambda pricing"
            - "How do I set up a VPC?"
            """)
        
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state["messages"] = [
                {
                    "role": "assistant", 
                    "content": "Hello! I'm your AWS expert assistant. I have access to AWS documentation and can help you with AWS services, best practices, and troubleshooting. What would you like to know about AWS?"
                }
            ]
        
        # Display chat history
        for msg in st.session_state["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask me anything about AWS..."):
            print(f"DEBUG: User input received: {prompt}")
            
            # Add user message to history
            st.session_state["messages"].append({"role": "user", "content": prompt})
            print(f"DEBUG: User message added to history")
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate and display assistant response
            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking and consulting AWS resources..."):
                    try:
                        print("DEBUG: Starting response generation")
                        
                        # Get conversation history (excluding the initial greeting)
                        conversation_history = st.session_state["messages"][1:]
                        print(f"DEBUG: Conversation history length: {len(conversation_history)}")
                        
                        # Generate response using the LiteLLM agent
                        print("DEBUG: Calling state.llm.generate_str")
                        response = await state.llm.generate_str(
                            message=prompt,
                            request_params=RequestParams(
                                use_history=True,
                                history=conversation_history,
                                max_tokens=4000,
                                temperature=0.7
                            ),
                        )
                        print(f"DEBUG: Response generated: {response[:100]}...")
                        
                        st.markdown(response)
                        
                        # Add assistant response to history
                        st.session_state["messages"].append({
                            "role": "assistant", 
                            "content": response
                        })
                        print("DEBUG: Assistant response added to history")
                        
                    except Exception as e:
                        print(f"DEBUG: Error during response generation: {str(e)}")
                        print(f"DEBUG: Error type: {type(e)}")
                        import traceback
                        print(f"DEBUG: Traceback: {traceback.format_exc()}")
                        
                        error_msg = f"❌ Error: {str(e)}"
                        st.error(error_msg)
                        st.session_state["messages"].append({
                            "role": "assistant", 
                            "content": error_msg
                        })
    
    except Exception as e:
        print(f"DEBUG: Main exception caught: {str(e)}")
        print(f"DEBUG: Exception type: {type(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        
        st.error(f"Failed to initialize AWS MCP Agent: {str(e)}")
        st.info("Please check your configuration and try again.")


def run_streamlit_app():
    """Run the Streamlit app with asyncio"""
    print("DEBUG: Starting run_streamlit_app")
    try:
        print("DEBUG: Running asyncio.run(main())")
        asyncio.run(main())
        print("DEBUG: asyncio.run(main()) completed")
    except Exception as e:
        print(f"DEBUG: Application error: {str(e)}")
        print(f"DEBUG: Error type: {type(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        st.error(f"Application error: {str(e)}")


if __name__ == "__main__":
    print("DEBUG: Starting application")
    run_streamlit_app()
    print("DEBUG: Application finished")


