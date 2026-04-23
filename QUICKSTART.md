# Jenkins MCP Server - Quick Start Guide

## What You Just Created

A custom Model Context Protocol (MCP) server that allows GitHub Copilot (and other MCP clients) to interact with Jenkins directly. No 3rd party MCP services needed - this runs locally on your machine.

## Features

### 📋 Job Management
- List all jobs
- Get job details and configuration
- Create, delete, enable, and disable jobs

### 🚀 Build Operations  
- Trigger builds (with parameters)
- View build information
- Get console output
- Stop running builds
- Monitor build status

### 🔍 Monitoring
- View build queue
- List running builds
- Get node/agent status
- Pipeline stage information

## Quick Start

### 1. Installation

```bash
cd /Users/diabf/jenkins-mcp-server
pip install -e .
```

### 2. Configuration

Create a `.env` file or export environment variables:

```bash
export JENKINS_URL=https://your-jenkins.com
export JENKINS_USER=your-username
export JENKINS_TOKEN=your-api-token
```

**Important:** Use an API token, not your password!  
Generate it at: Jenkins → Your User → Configure → API Token → Add new Token

### 3. Test Connection

```bash
python setup.py
```

This will verify your installation and connection to Jenkins.

### 4. Configure GitHub Copilot

Add to your MCP configuration file:

**macOS:**
```bash
~/Library/Application Support/Code/User/globalStorage/github.copilot-chat/mcpServers.json
```

**Linux:**
```bash
~/.config/Code/User/globalStorage/github.copilot-chat/mcpServers.json
```

**Windows:**
```
%APPDATA%\Code\User\globalStorage\github.copilot-chat\mcpServers.json
```

Configuration:
```json
{
  "jenkins": {
    "command": "python",
    "args": ["-m", "jenkins_mcp_server.server"],
    "env": {
      "JENKINS_URL": "https://your-jenkins-url.com",
      "JENKINS_USER": "your-username",
      "JENKINS_TOKEN": "your-api-token"
    }
  }
}
```

### 5. Restart and Use

1. Restart VS Code or reload the GitHub Copilot extension
2. Start chatting with Copilot!

## Example Commands

Once configured, you can ask GitHub Copilot things like:

- "List all Jenkins jobs"
- "Show me the status of the 'build-api' job"
- "Trigger a build for 'deploy-prod' job"
- "Get the console output for build #42 of 'integration-tests'"
- "What builds are currently running?"
- "Show me the build queue"
- "Get details about the last build of 'nightly-build'"
- "Disable the 'old-job' job"
- "What Jenkins nodes are available?"

## Available Tools

The MCP server provides these tools to Copilot:

1. **list_jobs** - List all jobs
2. **get_job** - Get job details
3. **get_job_config** - Get job XML config
4. **create_job** - Create new job
5. **delete_job** - Delete a job
6. **enable_job** - Enable disabled job
7. **disable_job** - Disable a job
8. **build_job** - Trigger build (with params)
9. **get_build_info** - Get build details
10. **get_build_console** - Get console output
11. **stop_build** - Stop running build
12. **get_queue** - View build queue
13. **get_nodes** - List Jenkins nodes
14. **get_build_stages** - Get pipeline stages
15. **get_last_build** - Get last build info
16. **get_running_builds** - List running builds

## Troubleshooting

### Can't connect to Jenkins
- Verify JENKINS_URL is accessible from your machine
- Check that you're using an API token, not a password
- Ensure your Jenkins user has appropriate permissions
- Test with `python setup.py`

### MCP server not showing up in Copilot
- Check the MCP configuration file path is correct
- Verify the JSON syntax is valid
- Restart VS Code completely
- Check Copilot logs for errors

### SSL/Certificate errors
- If using self-signed certificates, you may need to handle SSL verification
- Consider using a VPN if Jenkins is behind a corporate firewall

## Project Structure

```
jenkins-mcp-server/
├── jenkins_mcp_server/
│   ├── __init__.py
│   └── server.py          # Main MCP server implementation
├── examples/
│   ├── usage_example.py   # Example usage and test script
│   └── mcp-config.json    # Sample MCP configuration
├── .env.example           # Environment variables template
├── .gitignore
├── README.md              # Full documentation
├── QUICKSTART.md          # This file
├── pyproject.toml         # Package configuration
└── setup.py               # Setup and test script
```

## Security Best Practices

- ✅ Always use API tokens, never passwords
- ✅ Store credentials in environment variables, not in code
- ✅ Use HTTPS for Jenkins URL
- ✅ Limit API token permissions to what's needed
- ✅ Don't commit `.env` file to version control
- ✅ Rotate API tokens periodically

## Next Steps

1. ✅ Installation complete
2. ✅ Jenkins connection verified  
3. ✅ MCP configuration added
4. ✅ Ready to use with GitHub Copilot!

Try asking Copilot: **"List all my Jenkins jobs"**

## Need Help?

- Check `README.md` for detailed documentation
- Run `python setup.py` to test your setup
- See `examples/usage_example.py` for manual testing
- Review logs in VS Code output panel (MCP section)

---

**Congratulations!** 🎉 You now have a fully functional Jenkins MCP server that works locally without any 3rd party services.
