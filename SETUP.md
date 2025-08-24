

# Setup Guide for AWS MCP Agent Chatbot

This guide will help you set up the AWS MCP Agent Chatbot with your own LiteLLM server and API credentials.

## Prerequisites

- Python 3.8+
- Access to a LiteLLM server with Claude model
- Basic knowledge of environment variables and configuration files

## Step-by-Step Setup

### 1. Clone and Install Dependencies

```bash
git clone <your-repository-url>
cd aws-mcp-agent
pip install -r requirements.txt
```

### 2. Configure Your Environment

#### Copy Example Configuration Files

```bash
# Copy all example files
cp mcp_agent.config.yaml.example mcp_agent.config.yaml
cp mcp_agent.secrets.yaml.example mcp_agent.secrets.yaml
cp .env.example .env
```

#### Edit .env File

Open `.env` in your text editor and replace the placeholder values:

```bash
# Replace these with your actual values
LITELLM_BASE_URL=http://your-litellm-server:7177
LITELLM_API_KEY=sk-your-actual-api-key
LITELLM_MODEL=Your Actual Model Name
```

**Example values:**
```bash
LITELLM_BASE_URL=http://ec2-98-86-51-242.compute-1.amazonaws.com:7177
LITELLM_API_KEY=sk-123123123
LITELLM_MODEL=US Claude 3.7 Sonnet By Anthropic (Served via LiteLLM)
```

#### Edit mcp_agent.secrets.yaml

Open `mcp_agent.secrets.yaml` and update the LiteLLM configuration:

```yaml
litellm:
  base_url: "http://your-litellm-server:7177"
  api_key: "sk-your-actual-api-key"
  default_model: "Your Actual Model Name"
```

### 3. Test Your Configuration

#### Option A: Demo Mode (Recommended for Testing)

Run the demo application with simulated AWS tools:

```bash
streamlit run demo_app.py --server.port 8501
```

This mode:
- ✅ Tests your LiteLLM connection
- ✅ Simulates AWS tool responses
- ✅ Perfect for verifying setup

#### Option B: Full MCP Agent Mode

Run the full application with real AWS MCP server:

```bash
streamlit run streamlit_app.py --server.port 8501
```

This mode:
- ✅ Uses real AWS MCP server
- ✅ Requires AWS credentials configured
- ✅ Production-ready functionality

### 4. Verify Everything Works

1. **Open your browser** to `http://localhost:8501`
2. **Check the sidebar** shows:
   - ✅ LiteLLM Connected
   - Your model name
   - Available AWS tools
3. **Test with a query** like "List my EC2 instances"
4. **Verify response** is generated correctly

## Configuration Details

### Environment Variables (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| `LITELLM_BASE_URL` | Your LiteLLM server URL | `http://server:7177` |
| `LITELLM_API_KEY` | Your API key for LiteLLM | `sk-your-key` |
| `LITELLM_MODEL` | Model name as configured in LiteLLM | `Claude 3.5 Sonnet` |

### MCP Agent Configuration (mcp_agent.config.yaml)

- **Agent Instructions**: Customize the AI assistant's behavior
- **Server Configuration**: AWS MCP server settings
- **Logging**: Adjust log levels for debugging

### Secrets Configuration (mcp_agent.secrets.yaml)

- **LiteLLM Credentials**: API keys and server details
- **AWS Credentials**: Optional, for production AWS integration

## Security Best Practices

### ✅ DO:
- Keep `.env` and `mcp_agent.secrets.yaml` files private
- Use environment variables in production
- Regularly rotate API keys
- Use IAM roles for AWS access when possible

### ❌ DON'T:
- Commit secrets to version control
- Share API keys in chat or email
- Use production credentials for testing
- Hardcode secrets in application code

## Troubleshooting

### Common Issues

#### 1. "Configure in .env file" appears in UI
**Problem**: Environment variables not loaded
**Solution**: 
```bash
# Check .env file exists and has correct values
cat .env
# Restart the application
```

#### 2. LiteLLM Connection Failed
**Problem**: Cannot connect to LiteLLM server
**Solution**:
```bash
# Test connection manually
curl -X POST "http://your-server:7177/v1/chat/completions" \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"model":"your-model","messages":[{"role":"user","content":"test"}]}'
```

#### 3. AWS MCP Server Not Found
**Problem**: AWS MCP server installation issues
**Solution**:
```bash
# Install AWS MCP server
pip install awslabs.aws-api-mcp-server
# Or use uvx
uvx awslabs.aws-api-mcp-server
```

### Getting Help

1. **Check logs**: Look for error messages in the terminal
2. **Verify configuration**: Ensure all files are properly configured
3. **Test components**: Try demo mode first, then full mode
4. **Check dependencies**: Ensure all packages are installed

## Production Deployment

### Environment Setup
- Use proper secret management (AWS Secrets Manager, etc.)
- Configure proper logging and monitoring
- Set up health checks and auto-restart
- Use production WSGI server (not Streamlit's dev server)

### AWS Integration
- Configure AWS credentials via IAM roles
- Set up proper VPC and security groups
- Enable CloudTrail for audit logging
- Use least-privilege access policies

## Next Steps

Once everything is working:

1. **Customize the agent**: Edit instructions in `mcp_agent.config.yaml`
2. **Add more tools**: Explore additional MCP servers
3. **Enhance UI**: Modify Streamlit interface as needed
4. **Deploy to production**: Follow production deployment guide

## Support

If you encounter issues:
1. Check this setup guide first
2. Review the main README.md
3. Check the troubleshooting section
4. Open an issue with detailed error messages

Happy chatting with your AWS MCP Agent! 🚀


