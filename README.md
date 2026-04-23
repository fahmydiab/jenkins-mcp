# Jenkins MCP Server

A Model Context Protocol (MCP) server for comprehensive Jenkins integration.

## Features

- **Job Management**: List, get details, create, delete, enable/disable jobs
- **Build Operations**: Trigger builds, get build info, view console logs
- **Parameters**: Support for parameterized builds
- **Build Status**: Monitor build status and results
- **Pipeline Support**: Work with Jenkins pipelines
- **Queue Management**: View build queue

## Installation

```bash
pip install -e .
```

## Configuration

Set the following environment variables:

- `JENKINS_URL`: Your Jenkins server URL (e.g., `https://jenkins.example.com`)
- `JENKINS_USER`: Jenkins username
- `JENKINS_TOKEN`: Jenkins API token (not password - generate from User > Configure > API Token)

## Usage

### Running the server

```bash
jenkins-mcp
```

### Available Tools

1. **list_jobs** - List all Jenkins jobs
2. **get_job** - Get details about a specific job
3. **get_job_config** - Get job configuration XML
4. **create_job** - Create a new Jenkins job
5. **delete_job** - Delete a Jenkins job
6. **enable_job** - Enable a disabled job
7. **disable_job** - Disable a job
8. **build_job** - Trigger a job build (with optional parameters)
9. **get_build_info** - Get information about a specific build
10. **get_build_console** - Get console output for a build
11. **stop_build** - Stop a running build
12. **get_queue** - View the build queue
13. **get_nodes** - List Jenkins nodes/agents
14. **get_build_stages** - Get pipeline stages for a build

## Example Configuration for Copilot

Add to your MCP settings (e.g., `~/Library/Application Support/Code/User/globalStorage/github.copilot-chat/mcpServers.json`):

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

## Security Notes

- Always use API tokens, never passwords
- Store credentials in environment variables or secure credential managers
- Ensure your Jenkins server uses HTTPS
- Limit token permissions to only what's needed
