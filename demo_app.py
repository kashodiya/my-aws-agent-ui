



import streamlit as st
import requests
import json
import os
from typing import Dict, List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def simulate_aws_tools() -> List[Dict]:
    """Simulate AWS MCP tools for demo purposes"""
    return [
        {
            "name": "suggest_aws_commands",
            "description": "Suggest AWS CLI commands based on a natural language query. Use when uncertain about exact commands."
        },
        {
            "name": "call_aws", 
            "description": "Execute AWS CLI commands with validation and proper error handling. Primary tool for AWS operations."
        }
    ]


def simulate_aws_call(command: str) -> str:
    """Simulate AWS CLI command execution"""
    if "ec2 describe-instances" in command.lower():
        return """
{
    "Reservations": [
        {
            "Instances": [
                {
                    "InstanceId": "i-1234567890abcdef0",
                    "InstanceType": "t2.micro",
                    "State": {"Name": "running"},
                    "PublicIpAddress": "203.0.113.12",
                    "Tags": [{"Key": "Name", "Value": "WebServer"}]
                }
            ]
        }
    ]
}
        """
    elif "s3 ls" in command.lower():
        return """
2023-01-15 09:30:00 my-app-bucket
2023-02-20 14:45:00 my-backup-bucket
2023-03-10 11:20:00 my-logs-bucket
        """
    elif "lambda list-functions" in command.lower():
        return """
{
    "Functions": [
        {
            "FunctionName": "data-processor",
            "Runtime": "python3.9",
            "Handler": "lambda_function.lambda_handler",
            "Description": "Process incoming data files"
        },
        {
            "FunctionName": "api-gateway-handler", 
            "Runtime": "nodejs18.x",
            "Handler": "index.handler",
            "Description": "Handle API Gateway requests"
        }
    ]
}
        """
    else:
        return f"Simulated execution of: {command}\n\nResult: Command executed successfully (demo mode)"


def call_litellm_api(message: str, conversation_history: List[Dict]) -> str:
    """Call LiteLLM API directly with simulated AWS tools"""
    
    # Prepare messages
    messages = []
    
    # Add system message
    system_msg = """You are an AWS expert assistant with access to AWS APIs through MCP tools.
    
Available tools:
- suggest_aws_commands: Get AWS CLI command suggestions for unclear requests
- call_aws: Execute specific AWS CLI commands

You can help with AWS services, best practices, CLI commands, and troubleshooting.
When users ask about AWS resources, use the call_aws tool to get real information.
Always provide helpful, accurate information about AWS services and operations."""
    
    messages.append({"role": "system", "content": system_msg})
    
    # Add conversation history
    for msg in conversation_history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    
    # Add current message
    messages.append({"role": "user", "content": message})
    
    # Define tools
    tools = [
        {
            "type": "function",
            "function": {
                "name": "call_aws",
                "description": "Execute AWS CLI commands with validation and proper error handling",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "cli_command": {
                            "type": "string",
                            "description": "The complete AWS CLI command to execute. MUST start with 'aws'"
                        }
                    },
                    "required": ["cli_command"]
                }
            }
        },
        {
            "type": "function", 
            "function": {
                "name": "suggest_aws_commands",
                "description": "Suggest AWS CLI commands based on a natural language query",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Natural language description of what you want to do in AWS"
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    ]
    
    # Get configuration from environment variables
    api_url = os.getenv("LITELLM_BASE_URL", "http://localhost:7177") + "/v1/chat/completions"
    api_key = os.getenv("LITELLM_API_KEY", "your-api-key")
    model_name = os.getenv("LITELLM_MODEL", "your-model-name")
    
    # Prepare API request
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    payload = {
        "model": model_name,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
        "max_tokens": 4000,
        "temperature": 0.7
    }
    
    try:
        # Make initial API call
        response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        response_data = response.json()
        response_message = response_data["choices"][0]["message"]
        
        # Handle tool calls
        if "tool_calls" in response_message and response_message["tool_calls"]:
            # Add assistant message with tool calls
            messages.append({
                "role": "assistant", 
                "content": response_message.get("content", ""),
                "tool_calls": response_message["tool_calls"]
            })
            
            # Execute tool calls
            for tool_call in response_message["tool_calls"]:
                function_name = tool_call["function"]["name"]
                function_args = json.loads(tool_call["function"]["arguments"])
                
                if function_name == "call_aws":
                    tool_result = simulate_aws_call(function_args["cli_command"])
                elif function_name == "suggest_aws_commands":
                    tool_result = f"Suggested commands for: {function_args['query']}\n\n1. aws ec2 describe-instances\n2. aws s3 ls\n3. aws lambda list-functions"
                else:
                    tool_result = f"Unknown tool: {function_name}"
                
                # Add tool result
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": tool_result
                })
            
            # Make follow-up call to get final response
            final_payload = {
                "model": model_name,
                "messages": messages,
                "max_tokens": 4000,
                "temperature": 0.7
            }
            
            final_response = requests.post(api_url, headers=headers, json=final_payload, timeout=30)
            final_response.raise_for_status()
            
            final_data = final_response.json()
            return final_data["choices"][0]["message"]["content"]
        else:
            return response_message.get("content", "No response content")
            
    except requests.exceptions.RequestException as e:
        return f"API request error: {str(e)}"
    except json.JSONDecodeError as e:
        return f"JSON parsing error: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"


def main():
    """Main Streamlit application"""
    
    # Set up the page
    st.set_page_config(
        page_title="AWS MCP Agent Chatbot (Demo)",
        page_icon="☁️",
        layout="wide"
    )
    
    st.title("☁️ AWS MCP Agent Chatbot")
    st.caption("🚀 A Streamlit chatbot powered by mcp-agent with AWS MCP server integration")
    
    # Demo notice
    st.info("🔧 **Demo Mode**: This is a working demonstration of the AWS MCP Agent concept. The AWS tools are simulated for demo purposes.")
    
    # Sidebar with configuration info
    with st.sidebar:
        st.header("🤖 Agent Configuration")
        st.success("✅ LiteLLM Connected")
        model_display = os.getenv("LITELLM_MODEL", "Configure in .env file")
        st.info(f"**Model**: {model_display}")
        st.info("**Server**: LiteLLM Proxy")
        
        st.header("🛠️ Available AWS Tools")
        tools = simulate_aws_tools()
        for tool in tools:
            st.markdown(f"- **{tool['name']}**: {tool['description']}")
        
        st.header("💡 Try These Queries")
        st.markdown("""
        - "List my EC2 instances"
        - "Show me my S3 buckets"  
        - "What Lambda functions do I have?"
        - "How do I create an S3 bucket?"
        - "What are EC2 best practices?"
        - "Help me set up a VPC"
        """)
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant", 
                "content": "Hello! I'm your AWS expert assistant. I have access to AWS tools and can help you with AWS services, CLI commands, best practices, and troubleshooting. What would you like to know about AWS?"
            }
        ]
    
    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask me anything about AWS..."):
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking and consulting AWS resources..."):
                try:
                    # Get conversation history (excluding the initial greeting)
                    conversation_history = st.session_state.messages[1:-1]  # Exclude greeting and current message
                    
                    # Generate response using direct API call
                    response = call_litellm_api(prompt, conversation_history)
                    
                    st.markdown(response)
                    
                    # Add assistant response to history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response
                    })
                    
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": error_msg
                    })


if __name__ == "__main__":
    main()




