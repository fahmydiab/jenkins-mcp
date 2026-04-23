#!/usr/bin/env python3
"""Jenkins MCP Server - Comprehensive Jenkins integration via MCP."""

import os
import sys
import json
import logging
from typing import Any, Optional
import asyncio

import jenkins
from mcp.server import Server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)
import mcp.server.stdio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("jenkins-mcp-server")

# Initialize MCP server
app = Server("jenkins-mcp-server")

# Global Jenkins client
jenkins_client: Optional[jenkins.Jenkins] = None


def get_jenkins_client() -> jenkins.Jenkins:
    """Get or create Jenkins client."""
    global jenkins_client
    
    if jenkins_client is None:
        jenkins_url = os.getenv("JENKINS_URL")
        jenkins_user = os.getenv("JENKINS_USER")
        jenkins_token = os.getenv("JENKINS_TOKEN")
        verify_ssl = os.getenv("JENKINS_VERIFY_SSL", "true").lower() != "false"
        
        if not all([jenkins_url, jenkins_user, jenkins_token]):
            raise ValueError(
                "Missing required environment variables: JENKINS_URL, JENKINS_USER, JENKINS_TOKEN"
            )
        
        # Clear proxy environment variables
        for var in ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'no_proxy', 'NO_PROXY']:
            os.environ.pop(var, None)
        
        # Disable SSL warnings if verification is disabled
        if not verify_ssl:
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            logger.warning("SSL verification disabled - use only for trusted networks")
        
        # Create Jenkins client
        jenkins_client = jenkins.Jenkins(
            jenkins_url,
            username=jenkins_user,
            password=jenkins_token,
            timeout=30
        )
        
        # REPLACE the entire session with a clean one to avoid proxy issues
        import requests
        new_session = requests.Session()
        new_session.auth = (jenkins_user, jenkins_token)
        new_session.headers.update({'Content-Type': 'application/x-www-form-urlencoded'})
        if verify_ssl:
            new_session.verify = True
        else:
            new_session.verify = False
        new_session.trust_env = False  # Ignore proxy env vars
        new_session.proxies = {}  # Force no proxy
        
        # Replace the Jenkins client session
        jenkins_client._session = new_session
        
        # Verify connection (skip version check - just try listing jobs)
        try:
            # Skip version check since it might hit a problematic endpoint
            # Just verify we can access the API
            test_response = jenkins_client._session.get(
                f"{jenkins_url}/api/json",
                timeout=jenkins_client.timeout
            )
            test_response.raise_for_status()
            logger.info(f"Connected to Jenkins successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Jenkins: {e}")
            raise
    
    return jenkins_client


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available Jenkins tools."""
    return [
        Tool(
            name="list_jobs",
            description="List all Jenkins jobs with their status",
            inputSchema={
                "type": "object",
                "properties": {
                    "folder": {
                        "type": "string",
                        "description": "Optional folder path to list jobs from"
                    },
                    "view": {
                        "type": "string",
                        "description": "Optional view name to filter jobs"
                    }
                }
            }
        ),
        Tool(
            name="get_job",
            description="Get detailed information about a specific Jenkins job",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="get_job_config",
            description="Get the XML configuration of a Jenkins job",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="create_job",
            description="Create a new Jenkins job from XML configuration",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    },
                    "config_xml": {
                        "type": "string",
                        "description": "Job configuration as XML string"
                    }
                },
                "required": ["name", "config_xml"]
            }
        ),
        Tool(
            name="delete_job",
            description="Delete a Jenkins job",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="enable_job",
            description="Enable a disabled Jenkins job",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="disable_job",
            description="Disable a Jenkins job",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="build_job",
            description="Trigger a Jenkins job build with optional parameters",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    },
                    "parameters": {
                        "type": "object",
                        "description": "Build parameters as key-value pairs"
                    },
                    "token": {
                        "type": "string",
                        "description": "Optional build token"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="get_build_info",
            description="Get information about a specific build",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    },
                    "number": {
                        "type": "integer",
                        "description": "Build number (use 'last' for latest build)"
                    }
                },
                "required": ["name", "number"]
            }
        ),
        Tool(
            name="get_build_console",
            description="Get console output for a specific build",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    },
                    "number": {
                        "type": "integer",
                        "description": "Build number"
                    }
                },
                "required": ["name", "number"]
            }
        ),
        Tool(
            name="stop_build",
            description="Stop a running build",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    },
                    "number": {
                        "type": "integer",
                        "description": "Build number"
                    }
                },
                "required": ["name", "number"]
            }
        ),
        Tool(
            name="get_queue",
            description="Get the current Jenkins build queue",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_nodes",
            description="List all Jenkins nodes/agents",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_build_stages",
            description="Get pipeline stages information for a build",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    },
                    "number": {
                        "type": "integer",
                        "description": "Build number"
                    }
                },
                "required": ["name", "number"]
            }
        ),
        Tool(
            name="get_last_build",
            description="Get the last build information for a job",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Job name"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="get_running_builds",
            description="Get all currently running builds",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls for Jenkins operations."""
    try:
        jc = get_jenkins_client()
        
        if name == "list_jobs":
            folder = arguments.get("folder")
            view_name = arguments.get("view")
            
            if view_name:
                jobs = jc.get_jobs(view_name=view_name)
            else:
                jobs = jc.get_jobs(folder_depth=folder)
            
            result = []
            for job in jobs:
                result.append({
                    "name": job["name"],
                    "url": job["url"],
                    "color": job.get("color", "notbuilt"),
                })
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_job":
            job_name = arguments["name"]
            job_info = jc.get_job_info(job_name)
            
            # Extract relevant info
            result = {
                "name": job_info["name"],
                "url": job_info["url"],
                "description": job_info.get("description"),
                "buildable": job_info.get("buildable"),
                "color": job_info.get("color"),
                "lastBuild": job_info.get("lastBuild"),
                "lastSuccessfulBuild": job_info.get("lastSuccessfulBuild"),
                "lastFailedBuild": job_info.get("lastFailedBuild"),
                "healthReport": job_info.get("healthReport"),
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_job_config":
            job_name = arguments["name"]
            config = jc.get_job_config(job_name)
            
            return [TextContent(
                type="text",
                text=config
            )]
        
        elif name == "create_job":
            job_name = arguments["name"]
            config_xml = arguments["config_xml"]
            
            jc.create_job(job_name, config_xml)
            
            return [TextContent(
                type="text",
                text=f"Successfully created job: {job_name}"
            )]
        
        elif name == "delete_job":
            job_name = arguments["name"]
            jc.delete_job(job_name)
            
            return [TextContent(
                type="text",
                text=f"Successfully deleted job: {job_name}"
            )]
        
        elif name == "enable_job":
            job_name = arguments["name"]
            jc.enable_job(job_name)
            
            return [TextContent(
                type="text",
                text=f"Successfully enabled job: {job_name}"
            )]
        
        elif name == "disable_job":
            job_name = arguments["name"]
            jc.disable_job(job_name)
            
            return [TextContent(
                type="text",
                text=f"Successfully disabled job: {job_name}"
            )]
        
        elif name == "build_job":
            job_name = arguments["name"]
            parameters = arguments.get("parameters", {})
            token = arguments.get("token")
            
            if parameters:
                queue_number = jc.build_job(job_name, parameters, token)
            else:
                queue_number = jc.build_job(job_name, token=token)
            
            return [TextContent(
                type="text",
                text=f"Build triggered for job: {job_name}\nQueue number: {queue_number}"
            )]
        
        elif name == "get_build_info":
            job_name = arguments["name"]
            build_number = arguments["number"]
            
            if isinstance(build_number, str) and build_number.lower() == "last":
                build_info = jc.get_build_info(job_name, jc.get_job_info(job_name)["lastBuild"]["number"])
            else:
                build_info = jc.get_build_info(job_name, build_number)
            
            result = {
                "number": build_info["number"],
                "url": build_info["url"],
                "result": build_info.get("result"),
                "building": build_info.get("building"),
                "duration": build_info.get("duration"),
                "timestamp": build_info.get("timestamp"),
                "builtOn": build_info.get("builtOn"),
                "changeSet": build_info.get("changeSet"),
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_build_console":
            job_name = arguments["name"]
            build_number = arguments["number"]
            
            console = jc.get_build_console_output(job_name, build_number)
            
            return [TextContent(
                type="text",
                text=console
            )]
        
        elif name == "stop_build":
            job_name = arguments["name"]
            build_number = arguments["number"]
            
            jc.stop_build(job_name, build_number)
            
            return [TextContent(
                type="text",
                text=f"Successfully stopped build #{build_number} for job: {job_name}"
            )]
        
        elif name == "get_queue":
            queue_info = jc.get_queue_info()
            
            result = []
            for item in queue_info:
                result.append({
                    "id": item["id"],
                    "task": item["task"]["name"],
                    "why": item.get("why"),
                    "stuck": item.get("stuck"),
                })
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_nodes":
            nodes = jc.get_nodes()
            
            result = []
            for node in nodes:
                node_info = jc.get_node_info(node["name"])
                result.append({
                    "name": node_info["displayName"],
                    "offline": node_info.get("offline"),
                    "temporarilyOffline": node_info.get("temporarilyOffline"),
                    "numExecutors": node_info.get("numExecutors"),
                })
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "get_build_stages":
            job_name = arguments["name"]
            build_number = arguments["number"]
            
            # Get workflow run details for pipeline stages
            try:
                stages_url = f"{jc.server}/job/{job_name}/{build_number}/wfapi/describe"
                import requests
                response = requests.get(
                    stages_url,
                    auth=(os.getenv("JENKINS_USER"), os.getenv("JENKINS_TOKEN"))
                )
                
                if response.status_code == 200:
                    stages_info = response.json()
                    return [TextContent(
                        type="text",
                        text=json.dumps(stages_info, indent=2)
                    )]
                else:
                    return [TextContent(
                        type="text",
                        text=f"Could not retrieve stages (status {response.status_code}). This might not be a pipeline job."
                    )]
            except Exception as e:
                return [TextContent(
                    type="text",
                    text=f"Error getting pipeline stages: {str(e)}"
                )]
        
        elif name == "get_last_build":
            job_name = arguments["name"]
            job_info = jc.get_job_info(job_name)
            
            if job_info.get("lastBuild"):
                last_build = jc.get_build_info(job_name, job_info["lastBuild"]["number"])
                result = {
                    "number": last_build["number"],
                    "url": last_build["url"],
                    "result": last_build.get("result"),
                    "building": last_build.get("building"),
                    "duration": last_build.get("duration"),
                    "timestamp": last_build.get("timestamp"),
                }
                
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            else:
                return [TextContent(
                    type="text",
                    text=f"No builds found for job: {job_name}"
                )]
        
        elif name == "get_running_builds":
            running_builds = jc.get_running_builds()
            
            result = []
            for build in running_builds:
                result.append({
                    "name": build["name"],
                    "number": build["number"],
                    "url": build["url"],
                    "node": build.get("node"),
                    "executor": build.get("executor"),
                })
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]
    
    except Exception as e:
        logger.error(f"Error in tool '{name}': {e}")
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]


async def main():
    """Main entry point for the MCP server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
