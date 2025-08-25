



import streamlit as st
import requests
import json
import os
from typing import Dict, List
from dotenv import load_dotenv

# Load environment variables from .env file
print("[DEBUG] Loading environment variables...")
load_dotenv()
print(f"[DEBUG] Environment loaded. LITELLM_BASE_URL: {os.getenv('LITELLM_BASE_URL', 'Not set')}")
print(f"[DEBUG] LITELLM_MODEL: {os.getenv('LITELLM_MODEL', 'Not set')}")


def simulate_aws_tools() -> List[Dict]:
    """Simulate AWS MCP tools for demo purposes"""
    print("[DEBUG] simulate_aws_tools() called")
    tools = [
        {
            "name": "suggest_aws_commands",
            "description": "Suggest AWS CLI commands based on a natural language query. Use when uncertain about exact commands."
        },
        {
            "name": "call_aws", 
            "description": "Execute AWS CLI commands with validation and proper error handling. Primary tool for AWS operations."
        }
    ]
    print(f"[DEBUG] Returning {len(tools)} simulated AWS tools")
    return tools


def simulate_aws_call(command: str) -> str:
    """Simulate AWS CLI command execution"""
    print(f"[DEBUG] simulate_aws_call() called with command: {command}")
    if "ec2 describe-instances" in command.lower():
        print("[DEBUG] Simulating EC2 describe-instances response")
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
        print("[DEBUG] Simulating S3 ls response")
        return """
2023-01-15 09:30:00 my-app-bucket
2023-02-20 14:45:00 my-backup-bucket
2023-03-10 11:20:00 my-logs-bucket
        """
    elif "lambda list-functions" in command.lower():
        print("[DEBUG] Simulating Lambda list-functions response")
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
    elif "ce get-cost-and-usage" in command.lower():
        print("[DEBUG] Simulating Cost Explorer get-cost-and-usage response")
        return """
{
    "ResultsByTime": [
        {
            "TimePeriod": {
                "Start": "2024-11-01",
                "End": "2024-12-01"
            },
            "Total": {
                "BlendedCost": {
                    "Amount": "1247.83",
                    "Unit": "USD"
                }
            },
            "Groups": [
                {
                    "Keys": ["Amazon Elastic Compute Cloud - Compute"],
                    "Metrics": {
                        "BlendedCost": {
                            "Amount": "456.78",
                            "Unit": "USD"
                        }
                    }
                },
                {
                    "Keys": ["Amazon Simple Storage Service"],
                    "Metrics": {
                        "BlendedCost": {
                            "Amount": "234.56",
                            "Unit": "USD"
                        }
                    }
                },
                {
                    "Keys": ["Amazon Relational Database Service"],
                    "Metrics": {
                        "BlendedCost": {
                            "Amount": "345.67",
                            "Unit": "USD"
                        }
                    }
                },
                {
                    "Keys": ["AWS Lambda"],
                    "Metrics": {
                        "BlendedCost": {
                            "Amount": "89.12",
                            "Unit": "USD"
                        }
                    }
                },
                {
                    "Keys": ["Amazon CloudWatch"],
                    "Metrics": {
                        "BlendedCost": {
                            "Amount": "121.70",
                            "Unit": "USD"
                        }
                    }
                }
            ]
        }
    ]
}
        """
    elif "ce get-dimension-values" in command.lower():
        print("[DEBUG] Simulating Cost Explorer get-dimension-values response")
        return """
{
    "DimensionValues": [
        {"Value": "Amazon Elastic Compute Cloud - Compute", "Attributes": {}},
        {"Value": "Amazon Simple Storage Service", "Attributes": {}},
        {"Value": "Amazon Relational Database Service", "Attributes": {}},
        {"Value": "AWS Lambda", "Attributes": {}},
        {"Value": "Amazon CloudWatch", "Attributes": {}},
        {"Value": "Amazon Virtual Private Cloud", "Attributes": {}}
    ]
}
        """
    else:
        print(f"[DEBUG] No specific simulation for command: {command}")
        return f"Simulated execution of: {command}\n\nResult: Command executed successfully (demo mode)"


def call_litellm_api(message: str, conversation_history: List[Dict]) -> str:
    """Call LiteLLM API directly with simulated AWS tools"""
    print(f"[DEBUG] call_litellm_api() called with message: {message[:100]}...")
    print(f"[DEBUG] Conversation history length: {len(conversation_history)}")
    
    # Get configuration from environment variables
    base_url = os.getenv("LITELLM_BASE_URL")
    api_key = os.getenv("LITELLM_API_KEY")
    model_name = os.getenv("LITELLM_MODEL")
    
    # Validate required configuration
    if not base_url:
        return "❌ Configuration Error: LITELLM_BASE_URL not set in environment variables. Please check your .env file."
    if not api_key:
        return "❌ Configuration Error: LITELLM_API_KEY not set in environment variables. Please check your .env file."
    if not model_name:
        return "❌ Configuration Error: LITELLM_MODEL not set in environment variables. Please check your .env file."
    
    api_url = base_url + "/v1/chat/completions"
    
    # Prepare messages
    messages = []
    print("[DEBUG] Preparing messages for API call")
    
    # Add system message
    system_msg = """You are an AWS expert assistant with access to AWS APIs through MCP tools.
    
Available tools:
- suggest_aws_commands: Get AWS CLI command suggestions for unclear requests
- call_aws: Execute specific AWS CLI commands

You can help with AWS services, best practices, CLI commands, and troubleshooting.
When users ask about AWS resources, use the call_aws tool to get real information.
Always provide helpful, accurate information about AWS services and operations."""
    
    messages.append({"role": "system", "content": system_msg})
    print("[DEBUG] System message added")
    
    # Add conversation history
    print(f"[DEBUG] Adding {len(conversation_history)} messages from conversation history")
    for i, msg in enumerate(conversation_history):
        messages.append({"role": msg["role"], "content": msg["content"]})
        print(f"[DEBUG] Added history message {i+1}: {msg['role']} - {msg['content'][:50]}...")
    
    # Add current message
    messages.append({"role": "user", "content": message})
    print("[DEBUG] Current user message added")
    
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
    
    print(f"[DEBUG] API URL: {api_url}")
    print(f"[DEBUG] Model: {model_name}")
    print(f"[DEBUG] API Key: {api_key[:10]}..." if api_key else "[DEBUG] API Key: Not set")
    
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
        print("[DEBUG] Making initial API call to LiteLLM...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        print(f"[DEBUG] API response status code: {response.status_code}")
        response.raise_for_status()
        print("[DEBUG] API call successful")
        
        response_data = response.json()
        print(f"[DEBUG] Response data keys: {list(response_data.keys())}")
        response_message = response_data["choices"][0]["message"]
        print(f"[DEBUG] Response message keys: {list(response_message.keys())}")
        
        # CLEAR DEBUG: Print full LLM response content
        llm_content = response_message.get('content', 'No content')
        print(f"[DEBUG] ===== LLM INITIAL RESPONSE START =====")
        print(f"[DEBUG] LLM Response Content: {llm_content}")
        print(f"[DEBUG] LLM Response Length: {len(llm_content)} characters")
        print(f"[DEBUG] ===== LLM INITIAL RESPONSE END =====")
        
        # Handle tool calls
        if "tool_calls" in response_message and response_message["tool_calls"]:
            print(f"[DEBUG] Found {len(response_message['tool_calls'])} tool calls")
            # Add assistant message with tool calls
            messages.append({
                "role": "assistant", 
                "content": response_message.get("content", ""),
                "tool_calls": response_message["tool_calls"]
            })
            
            # Execute tool calls
            for i, tool_call in enumerate(response_message["tool_calls"]):
                print(f"[DEBUG] Processing tool call {i+1}: {tool_call['function']['name']}")
                function_name = tool_call["function"]["name"]
                function_args = json.loads(tool_call["function"]["arguments"])
                print(f"[DEBUG] Function args: {function_args}")
                
                if function_name == "call_aws":
                    print(f"[DEBUG] Executing call_aws with command: {function_args['cli_command']}")
                    tool_result = simulate_aws_call(function_args["cli_command"])
                elif function_name == "suggest_aws_commands":
                    print(f"[DEBUG] Executing suggest_aws_commands with query: {function_args['query']}")
                    tool_result = f"Suggested commands for: {function_args['query']}\n\n1. aws ec2 describe-instances\n2. aws s3 ls\n3. aws lambda list-functions"
                else:
                    print(f"[DEBUG] Unknown tool called: {function_name}")
                    tool_result = f"Unknown tool: {function_name}"
                
                print(f"[DEBUG] Tool result length: {len(tool_result)} characters")
                
                # Add tool result
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": tool_result
                })
            
            # Make follow-up calls until no more tool calls are needed
            max_iterations = 3  # Prevent infinite loops
            iteration = 0
            
            while iteration < max_iterations:
                iteration += 1
                print(f"[DEBUG] Making follow-up API call iteration {iteration}")
                
                final_payload = {
                    "model": model_name,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": "auto",
                    "max_tokens": 4000,
                    "temperature": 0.7
                }
                
                final_response = requests.post(api_url, headers=headers, json=final_payload, timeout=30)
                print(f"[DEBUG] Final API response status code: {final_response.status_code}")
                final_response.raise_for_status()
                print("[DEBUG] Final API call successful")
                
                final_data = final_response.json()
                final_message = final_data["choices"][0]["message"]
                final_content = final_message.get("content", "")
                
                # CLEAR DEBUG: Print full final LLM response
                print(f"[DEBUG] ===== LLM FINAL RESPONSE ITERATION {iteration} START =====")
                print(f"[DEBUG] LLM Final Response Content: {final_content}")
                print(f"[DEBUG] LLM Final Response Length: {len(final_content)} characters")
                print(f"[DEBUG] Has tool calls: {'tool_calls' in final_message and final_message['tool_calls']}")
                print(f"[DEBUG] ===== LLM FINAL RESPONSE ITERATION {iteration} END =====")
                
                # Check if there are more tool calls
                if "tool_calls" in final_message and final_message["tool_calls"]:
                    print(f"[DEBUG] Found {len(final_message['tool_calls'])} additional tool calls in iteration {iteration}")
                    
                    # Add assistant message with tool calls
                    messages.append({
                        "role": "assistant", 
                        "content": final_content,
                        "tool_calls": final_message["tool_calls"]
                    })
                    
                    # Execute additional tool calls
                    for i, tool_call in enumerate(final_message["tool_calls"]):
                        print(f"[DEBUG] Processing additional tool call {i+1}: {tool_call['function']['name']}")
                        function_name = tool_call["function"]["name"]
                        function_args = json.loads(tool_call["function"]["arguments"])
                        print(f"[DEBUG] Additional function args: {function_args}")
                        
                        if function_name == "call_aws":
                            print(f"[DEBUG] Executing additional call_aws with command: {function_args['cli_command']}")
                            tool_result = simulate_aws_call(function_args["cli_command"])
                        elif function_name == "suggest_aws_commands":
                            print(f"[DEBUG] Executing additional suggest_aws_commands with query: {function_args['query']}")
                            tool_result = f"Suggested commands for: {function_args['query']}\n\n1. aws ec2 describe-instances\n2. aws s3 ls\n3. aws lambda list-functions"
                        else:
                            print(f"[DEBUG] Unknown additional tool called: {function_name}")
                            tool_result = f"Unknown tool: {function_name}"
                        
                        print(f"[DEBUG] Additional tool result length: {len(tool_result)} characters")
                        
                        # Add tool result
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": tool_result
                        })
                    
                    # Continue the loop to make another API call
                    continue
                else:
                    # No more tool calls, we have the final response
                    print(f"[DEBUG] No more tool calls, final response ready after {iteration} iterations")
                    
                    # Ensure we have actual content
                    if not final_content or final_content.strip() == "":
                        print("[DEBUG] Empty final content, using fallback")
                        return "I apologize, but I didn't receive a complete response. Please try your question again."
                    
                    return final_content
            
            # If we've reached max iterations, return what we have
            print(f"[DEBUG] Reached max iterations ({max_iterations}), returning current response")
            return final_content if final_content and final_content.strip() else "I apologize, but the response took too many steps to complete. Please try a simpler question."
        else:
            print("[DEBUG] No tool calls found, returning direct response")
            content = response_message.get("content", "No response content")
            
            # CLEAR DEBUG: Print full direct LLM response
            print(f"[DEBUG] ===== LLM DIRECT RESPONSE START =====")
            print(f"[DEBUG] LLM Direct Response Content: {content}")
            print(f"[DEBUG] LLM Direct Response Length: {len(content)} characters")
            print(f"[DEBUG] ===== LLM DIRECT RESPONSE END =====")
            
            # Ensure we have actual content
            if not content or content.strip() == "":
                print("[DEBUG] Empty direct content, using fallback")
                return "I apologize, but I didn't receive a complete response. Please try your question again."
            
            return content
            
    except requests.exceptions.RequestException as e:
        print(f"[DEBUG] API request error: {str(e)}")
        return f"API request error: {str(e)}"
    except json.JSONDecodeError as e:
        print(f"[DEBUG] JSON parsing error: {str(e)}")
        return f"JSON parsing error: {str(e)}"
    except Exception as e:
        print(f"[DEBUG] Unexpected error: {str(e)}")
        return f"Unexpected error: {str(e)}"


def main():
    """Main Streamlit application"""
    print("[DEBUG] Starting main Streamlit application")
    
    # Set up the page
    print("[DEBUG] Setting up Streamlit page configuration")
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
        
        # Check configuration status
        base_url = os.getenv("LITELLM_BASE_URL")
        api_key = os.getenv("LITELLM_API_KEY")
        model_name = os.getenv("LITELLM_MODEL")
        
        if base_url and api_key and model_name:
            st.success("✅ LiteLLM Connected")
            st.info(f"**Model**: {model_name}")
            st.info(f"**Server**: {base_url}")
        else:
            st.error("❌ Configuration Missing")
            st.warning("Please configure your .env file with:")
            st.code("""
LITELLM_BASE_URL=your_server_url
LITELLM_API_KEY=your_api_key
LITELLM_MODEL=your_model_name
""")
        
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
        print(f"[DEBUG] User input received: {prompt}")
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        print("[DEBUG] User message added to session state")
        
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
                    print("[DEBUG] Calling LiteLLM API...")
                    response = call_litellm_api(prompt, conversation_history)
                    
                    # CLEAR DEBUG: Print what we're about to display in Streamlit
                    print(f"[DEBUG] ===== STREAMLIT DISPLAY CONTENT START =====")
                    print(f"[DEBUG] Content to Display: {response}")
                    print(f"[DEBUG] Content Length: {len(response)} characters")
                    print(f"[DEBUG] ===== STREAMLIT DISPLAY CONTENT END =====")
                    
                    # Check if response is valid
                    if not response or response.strip() == "":
                        print("[DEBUG] Empty response received, using fallback message")
                        response = "I apologize, but I encountered an issue generating a response. Please try your question again."
                    
                    # Display the response
                    st.markdown(response)
                    print(f"[DEBUG] Response displayed in Streamlit")
                    
                    # Add assistant response to history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response
                    })
                    print(f"[DEBUG] Response added to session state")
                    
                except Exception as e:
                    print(f"[DEBUG] Exception in assistant response generation: {str(e)}")
                    import traceback
                    print(f"[DEBUG] Full traceback: {traceback.format_exc()}")
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": error_msg
                    })
                    print("[DEBUG] Error message added to session state")


if __name__ == "__main__":
    print("[DEBUG] Starting demo_app.py")
    main()
    print("[DEBUG] demo_app.py execution completed")




