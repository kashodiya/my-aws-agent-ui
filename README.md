

# AWS MCP Agent Chatbot

A Streamlit-based chatbot application that uses the mcp-agent framework with AWS MCP server integration and LiteLLM for Claude 3.5 Sonnet.

## Features

- 🤖 **AI Agent**: Built using the mcp-agent framework
- ☁️ **AWS Integration**: Uses awslabs.aws-api-mcp-server for AWS operations
- 🧠 **Claude 3.5 Sonnet**: Powered by Anthropic's Claude via LiteLLM
- 💬 **Chat Interface**: Interactive Streamlit web application
- 🛠️ **AWS Tools**: Access to AWS documentation and API operations

## Architecture

```
User Input → Streamlit UI → MCP Agent → AWS MCP Server → AWS APIs
                    ↓
            LiteLLM → Claude 3.5 Sonnet → Response
```

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure AWS Credentials** (if needed):
   - Set up AWS credentials via AWS CLI, environment variables, or IAM roles
   - The MCP server will use your default AWS configuration

3. **Configure the Application**:
   ```bash
   # Copy example configuration files
   cp mcp_agent.config.yaml.example mcp_agent.config.yaml
   cp mcp_agent.secrets.yaml.example mcp_agent.secrets.yaml
   cp .env.example .env
   
   # Edit the files with your actual values
   nano .env  # Add your LiteLLM server URL, API key, and model name
   ```

## Running the Application

### Demo Mode (Simulated AWS Tools)
```bash
streamlit run demo_app.py --server.port 53710 --server.address 0.0.0.0
```

### Full MCP Agent Mode (Real AWS Integration)
```bash
streamlit run streamlit_app.py --server.port 53710 --server.address 0.0.0.0
```

The application will be available at `http://localhost:53710`

## Configuration Files

### .env
Environment variables for the demo application:
```bash
LITELLM_BASE_URL=http://your-server:7177
LITELLM_API_KEY=sk-your-api-key
LITELLM_MODEL=US Claude 3.7 Sonnet By Anthropic (Served via LiteLLM)
```

### mcp_agent.config.yaml
- MCP server configuration
- AWS region settings
- Agent instructions and behavior

### mcp_agent.secrets.yaml
- API keys and sensitive configuration
- LiteLLM server credentials

**⚠️ Security Note**: All sensitive files (`.env`, `mcp_agent.secrets.yaml`) are included in `.gitignore` and will not be committed to version control.

## Usage Examples

Ask the chatbot questions like:
- "What AWS services are available for machine learning?"
- "How do I create an S3 bucket?"
- "What are the best practices for EC2 security?"
- "Show me information about AWS Lambda pricing"
- "How do I set up a VPC?"

## Components

### litellm_augmented_llm.py
Custom LiteLLM implementation that integrates with mcp-agent framework to use Claude 3.5 Sonnet via the LiteLLM proxy server.

### streamlit_app.py
Main Streamlit application that provides the chat interface and manages the conversation flow.

## Model Information

- **Model**: Configure in your `.env` file
- **Provider**: Anthropic (via LiteLLM)
- **Server**: Configure in your `.env` file
- **API Key**: Configure in your `.env` file

**⚠️ Important**: Never commit API keys or server URLs to version control!

## Dependencies

- mcp-agent: Core agent framework
- streamlit: Web interface
- litellm: LLM proxy and client
- awslabs.aws-api-mcp-server: AWS MCP server
- instructor: Structured generation support


