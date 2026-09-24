#!/usr/bin/env python3
"""
Simple test to verify MCP client-server connection
"""
import subprocess
import json
import sys

def test_mcp_connection():
    """Test MCP connection using subprocess"""
    print("🚀 Testing MCP Client-Server Connection")
    print("=" * 45)
    
    try:
        # Start the server process
        print("📡 Starting demo server...")
        proc = subprocess.Popen(
            ["uv", "run", "python", "demo.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Send initialization
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "TestClient", "version": "1.0"}
            }
        }
        
        print("🤝 Sending initialize request...")
        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()
        
        # Read response
        response = proc.stdout.readline()
        init_response = json.loads(response)
        print(f"✅ Server initialized: {init_response['result']['serverInfo']['name']}")
        
        # Send initialized notification
        initialized_notif = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        proc.stdin.write(json.dumps(initialized_notif) + "\n")
        proc.stdin.flush()
        
        # List tools
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        
        print("🔧 Requesting tools list...")
        proc.stdin.write(json.dumps(tools_request) + "\n")
        proc.stdin.flush()
        
        response = proc.stdout.readline()
        tools_response = json.loads(response)
        tools = tools_response['result']['tools']
        print(f"Found {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description']}")
        
        # Call add tool
        if tools:
            call_request = {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "add",
                    "arguments": {"a": 25, "b": 17}
                }
            }
            
            print("🧮 Calling add tool...")
            proc.stdin.write(json.dumps(call_request) + "\n")
            proc.stdin.flush()
            
            response = proc.stdout.readline()
            call_response = json.loads(response)
            result = call_response['result']['content'][0]['text']
            print(f"add(25, 17) = {result}")
        
        # List resources
        resources_request = {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "resources/list"
        }
        
        print("📚 Requesting resources list...")
        proc.stdin.write(json.dumps(resources_request) + "\n")
        proc.stdin.flush()
        
        response = proc.stdout.readline()
        resources_response = json.loads(response)
        resources = resources_response['result']['resources']
        print(f"Found {len(resources)} resources:")
        for resource in resources:
            print(f"  - {resource['uri']}: {resource['name']}")
        
        print("\n🎉 MCP client successfully connected to demo server!")
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False
    finally:
        if 'proc' in locals():
            proc.terminate()

if __name__ == "__main__":
    success = test_mcp_connection()
    sys.exit(0 if success else 1)