#!/usr/bin/env python3
"""
Quick setup script for Jenkins MCP Server
"""

import os
import sys
import subprocess
import json

def print_header(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_step(number, text):
    print(f"\n[Step {number}] {text}")

def main():
    print_header("Jenkins MCP Server Setup")
    
    # Step 1: Check Python version
    print_step(1, "Checking Python version...")
    if sys.version_info < (3, 10):
        print("❌ Python 3.10 or higher required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Step 2: Check if in correct directory
    print_step(2, "Verifying directory structure...")
    if not os.path.exists("jenkins_mcp_server/server.py"):
        print("❌ Please run this from the jenkins-mcp-server directory")
        sys.exit(1)
    print("✓ Directory structure looks good")
    
    # Step 3: Install package
    print_step(3, "Installing package...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-e", "."], 
                      check=True, capture_output=True)
        print("✓ Package installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        sys.exit(1)
    
    # Step 4: Check environment variables
    print_step(4, "Checking environment variables...")
    required_vars = ["JENKINS_URL", "JENKINS_USER", "JENKINS_TOKEN"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("\nPlease set them:")
        print("  export JENKINS_URL=https://your-jenkins-url.com")
        print("  export JENKINS_USER=your-username")
        print("  export JENKINS_TOKEN=your-api-token")
        print("\nOr create a .env file (see .env.example)")
    else:
        print("✓ All environment variables set")
        
        # Test connection
        print_step(5, "Testing Jenkins connection...")
        try:
            import jenkins
            client = jenkins.Jenkins(
                os.getenv("JENKINS_URL"),
                username=os.getenv("JENKINS_USER"),
                password=os.getenv("JENKINS_TOKEN")
            )
            version = client.get_version()
            print(f"✓ Connected to Jenkins version: {version}")
            
            jobs = client.get_jobs()
            print(f"✓ Found {len(jobs)} jobs")
            
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            print("\nTroubleshooting:")
            print("  1. Verify your Jenkins URL is correct")
            print("  2. Make sure you're using an API token (not password)")
            print("  3. Generate token: Jenkins > User > Configure > API Token")
    
    # Step 6: Show MCP configuration
    print_step(6, "MCP Configuration")
    config = {
        "jenkins": {
            "command": "python",
            "args": ["-m", "jenkins_mcp_server.server"],
            "env": {
                "JENKINS_URL": os.getenv("JENKINS_URL", "https://your-jenkins-url.com"),
                "JENKINS_USER": os.getenv("JENKINS_USER", "your-username"),
                "JENKINS_TOKEN": os.getenv("JENKINS_TOKEN", "your-api-token")
            }
        }
    }
    
    print("\nAdd this to your MCP configuration file:")
    print(f"\nLocation (macOS):")
    print("  ~/Library/Application Support/Code/User/globalStorage/github.copilot-chat/mcpServers.json")
    print(f"\nConfiguration:")
    print(json.dumps(config, indent=2))
    
    print_header("Setup Complete!")
    print("\n✓ Jenkins MCP Server is ready to use")
    print("\nYou can now:")
    print("  1. Restart GitHub Copilot / VS Code")
    print("  2. Use commands like 'List all Jenkins jobs'")
    print("  3. Trigger builds, view logs, and manage jobs via Copilot")
    print("\nFor more info, see README.md")

if __name__ == "__main__":
    main()
