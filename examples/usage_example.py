#!/usr/bin/env python3
"""
Example usage of Jenkins MCP Server

This demonstrates how to configure and use the Jenkins MCP server with GitHub Copilot.
"""

# Step 1: Install the package
# pip install -e /path/to/jenkins-mcp-server

# Step 2: Set up environment variables
# You can either:
# a) Create a .env file with:
#    JENKINS_URL=https://your-jenkins.com
#    JENKINS_USER=your-username
#    JENKINS_TOKEN=your-api-token
#
# b) Export them in your shell:
#    export JENKINS_URL=https://your-jenkins.com
#    export JENKINS_USER=your-username
#    export JENKINS_TOKEN=your-api-token

# Step 3: Configure in your MCP settings
# For GitHub Copilot, add to your MCP configuration file:
# Location varies by platform:
# - macOS: ~/Library/Application Support/Code/User/globalStorage/github.copilot-chat/mcpServers.json
# - Linux: ~/.config/Code/User/globalStorage/github.copilot-chat/mcpServers.json
# - Windows: %APPDATA%\Code\User\globalStorage\github.copilot-chat\mcpServers.json

MCP_CONFIG_EXAMPLE = {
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

# Step 4: Test the connection manually (optional)
# You can run this script to test your Jenkins connection:

if __name__ == "__main__":
    import os
    import jenkins
    
    # Load from environment
    jenkins_url = os.getenv("JENKINS_URL", "https://jenkins.example.com")
    jenkins_user = os.getenv("JENKINS_USER", "username")
    jenkins_token = os.getenv("JENKINS_TOKEN", "token")
    
    print(f"Testing connection to: {jenkins_url}")
    
    try:
        client = jenkins.Jenkins(jenkins_url, username=jenkins_user, password=jenkins_token)
        version = client.get_version()
        print(f"✓ Successfully connected to Jenkins version: {version}")
        
        # List first 5 jobs
        jobs = client.get_jobs()[:5]
        print(f"\n✓ Found {len(jobs)} jobs (showing first 5):")
        for job in jobs:
            print(f"  - {job['name']} ({job['color']})")
        
        print("\n✓ Jenkins MCP Server is ready to use!")
        print("\nAvailable commands in GitHub Copilot:")
        print("  - 'List all Jenkins jobs'")
        print("  - 'Get details for job X'")
        print("  - 'Trigger build for job X'")
        print("  - 'Show console output for job X build #Y'")
        print("  - 'Get all running builds'")
        print("  - And more!")
        
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Verify JENKINS_URL is correct and accessible")
        print("  2. Ensure you're using an API token, not a password")
        print("  3. Generate API token: Jenkins > User > Configure > API Token")
        print("  4. Check firewall and network access to Jenkins")
