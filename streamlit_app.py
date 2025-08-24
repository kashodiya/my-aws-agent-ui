

import streamlit as st
import asyncio
from typing import Optional
from dataclasses import dataclass

from mcp_agent.app import MCPApp
from mcp_agent.agents.agent import Agent
from mcp_agent.workflows.llm.augmented_llm import RequestParams
from litellm_augmented_llm import LiteLLMAugmentedLLM, LiteLLMConfig
from mcp import ListToolsResult


@dataclass
class AgentState:
    """Container for agent and its associated LLM"""
    agent: Agent
    llm: Optional[LiteLLMAugmentedLLM] = None


async def get_agent_state(key: str) -> AgentState:
    """Get or create agent state for AWS MCP agent"""
    if key not in st.session_state:
        # Create new agent with AWS MCP server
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
        
        # Initialize the agent
        await agent.initialize()
        
        # Create LiteLLM configuration
        config = LiteLLMConfig(
            base_url="http://ec2-98-86-51-242.compute-1.amazonaws.com:7177",
            api_key="sk-123123123",
            default_model="claude-3-5-sonnet-20241022"
        )
        
        # Attach LiteLLM
        llm = LiteLLMAugmentedLLM(agent, config)
        
        state = AgentState(agent=agent, llm=llm)
        st.session_state[key] = state
    else:
        state = st.session_state[key]
    
    return state


def format_list_tools_result(list_tools_result: ListToolsResult) -> str:
    """Format tools list for display"""
    if not list_tools_result or not hasattr(list_tools_result, 'tools'):
        return "No tools available"
    
    result = ""
    for tool in list_tools_result.tools:
        result += f"- **{tool.name}**: {tool.description}\n\n"
    return result


async def main():
    """Main Streamlit application"""
    
    # Initialize MCP app
    app = MCPApp(name="aws_mcp_agent")
    await app.initialize()
    
    # Set up the page
    st.set_page_config(
        page_title="AWS MCP Agent Chatbot",
        page_icon="☁️",
        layout="wide"
    )
    
    st.title("☁️ AWS MCP Agent Chatbot")
    st.caption("🚀 A Streamlit chatbot powered by mcp-agent with AWS MCP server integration")
    
    # Get agent state
    try:
        state = await get_agent_state("aws_agent")
        
        # Get and display available tools
        tools = await state.agent.list_tools()
        tools_str = format_list_tools_result(tools)
        
        with st.expander("🛠️ Available AWS Tools", expanded=False):
            st.markdown(tools_str)
        
        # Display model information
        with st.sidebar:
            st.header("🤖 Model Configuration")
            st.info(f"**Model**: {state.llm.config.default_model}")
            st.info(f"**Base URL**: {state.llm.config.base_url}")
            st.success("✅ AWS MCP Server Connected")
            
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
            # Add user message to history
            st.session_state["messages"].append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate and display assistant response
            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking and consulting AWS resources..."):
                    try:
                        # Get conversation history (excluding the initial greeting)
                        conversation_history = st.session_state["messages"][1:]
                        
                        # Generate response using the LiteLLM agent
                        response = await state.llm.generate_str(
                            message=prompt,
                            request_params=RequestParams(
                                use_history=True,
                                history=conversation_history,
                                max_tokens=4000,
                                temperature=0.7
                            ),
                        )
                        
                        st.markdown(response)
                        
                        # Add assistant response to history
                        st.session_state["messages"].append({
                            "role": "assistant", 
                            "content": response
                        })
                        
                    except Exception as e:
                        error_msg = f"❌ Error: {str(e)}"
                        st.error(error_msg)
                        st.session_state["messages"].append({
                            "role": "assistant", 
                            "content": error_msg
                        })
    
    except Exception as e:
        st.error(f"Failed to initialize AWS MCP Agent: {str(e)}")
        st.info("Please check your configuration and try again.")


def run_streamlit_app():
    """Run the Streamlit app with asyncio"""
    try:
        asyncio.run(main())
    except Exception as e:
        st.error(f"Application error: {str(e)}")


if __name__ == "__main__":
    run_streamlit_app()


