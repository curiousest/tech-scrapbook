#!/usr/bin/env python3
"""
LLM-powered MCP client that simulates user requests and calls tools
"""
import subprocess
import json
import sys
import re

class MCPClient:
    def __init__(self):
        self.proc = None
        self.request_id = 0
    
    def start_server(self):
        """Start the MCP server"""
        print("📡 Starting MCP server...")
        self.proc = subprocess.Popen(
            ["uv", "run", "python", "server.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
    
    def send_request(self, method, params=None):
        """Send JSON-RPC request to server"""
        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method
        }
        if params:
            request["params"] = params
        
        self.proc.stdin.write(json.dumps(request) + "\n")
        self.proc.stdin.flush()
        
        response = self.proc.stdout.readline()
        return json.loads(response)
    
    def send_notification(self, method, params=None):
        """Send notification (no response expected)"""
        notification = {
            "jsonrpc": "2.0",
            "method": method
        }
        if params:
            notification["params"] = params
        
        self.proc.stdin.write(json.dumps(notification) + "\n")
        self.proc.stdin.flush()
    
    def initialize(self):
        """Initialize MCP session"""
        print("🤝 Initializing session...")
        response = self.send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "LLM Client", "version": "1.0"}
        })
        
        self.send_notification("notifications/initialized")
        return response["result"]
    
    def list_tools(self):
        """Get available tools"""
        response = self.send_request("tools/list")
        return response["result"]["tools"]
    
    def call_tool(self, name, arguments):
        """Call a tool"""
        response = self.send_request("tools/call", {
            "name": name,
            "arguments": arguments
        })
        return response["result"]
    
    def close(self):
        """Close connection"""
        if self.proc:
            self.proc.terminate()

class SimpleLLM:
    """Simple LLM simulator that interprets user requests and calls tools"""
    
    def __init__(self, client):
        self.client = client
        self.tools = []
    
    def load_tools(self):
        """Load available tools from MCP server"""
        self.tools = self.client.list_tools()
        print(f"🔧 Loaded {len(self.tools)} tools:")
        for tool in self.tools:
            print(f"  - {tool['name']}: {tool['description']}")
    
    def parse_todo_request(self, user_input):
        """Parse user input to extract todo information"""
        # Simple parsing - look for patterns like "add X to todo list"
        patterns = [
            r"add (.+) to (?:the )?todo (?:list)?",
            r"(?:please )?(?:can you )?add (.+) to (?:my )?todo",
            r"todo:? (.+)",
            r"remember to (.+)",
            r"i need to (.+)"
        ]
        
        user_input_lower = user_input.lower()
        
        for pattern in patterns:
            match = re.search(pattern, user_input_lower, re.IGNORECASE)
            if match:
                task = match.group(1).strip()
                
                # Extract title and description
                if " - " in task:
                    title, description = task.split(" - ", 1)
                elif ": " in task:
                    title, description = task.split(": ", 1)
                else:
                    title = task
                    description = f"User requested: {task}"
                
                return {
                    "title": title.strip(),
                    "description": description.strip()
                }
        
        return None
    
    def process_request(self, user_input):
        """Process user request and determine appropriate tool call"""
        print(f"\n🧠 Processing user request: '{user_input}'")
        
        # Check if it's a todo request
        todo_info = self.parse_todo_request(user_input)
        
        if todo_info:
            print(f"✅ Detected todo request:")
            print(f"   Title: {todo_info['title']}")
            print(f"   Description: {todo_info['description']}")
            
            # Find the add_to_todo_list tool
            todo_tool = next((t for t in self.tools if t['name'] == 'add_to_todo_list'), None)
            
            if todo_tool:
                print("🚀 Calling add_to_todo_list tool...")
                result = self.client.call_tool("add_to_todo_list", todo_info)
                
                print("📝 Tool response:")
                if 'content' in result:
                    print(f"   {result['content'][0]['text']}")
                if 'structuredContent' in result:
                    content = result['structuredContent']
                    print(f"   ✓ Added: '{content['title']}' ({content['status']})")
                
                return True
            else:
                print("❌ No todo tool available")
                return False
        else:
            print("❓ Could not parse as todo request")
            print("💡 Try: 'add buy groceries to todo list' or 'remember to call mom'")
            return False

def simulate_user_interactions():
    """Simulate various user interactions"""
    
    # Test cases simulating different ways users might request todos
    test_cases = [
        "add buy groceries to the todo list",
        "please add finish the report to my todo",
        "todo: call mom this evening",
        "remember to schedule dentist appointment",
        "I need to review the quarterly budget - check all expense categories",
        "Add prepare presentation for Monday meeting to todo",
        "can you add walk the dog to todo list?",
        "something random that's not a todo request"
    ]
    
    client = MCPClient()
    
    try:
        # Initialize
        client.start_server()
        client.initialize()
        
        # Create LLM
        llm = SimpleLLM(client)
        llm.load_tools()
        
        print("\n" + "="*60)
        print("🤖 LLM CLIENT SIMULATION")
        print("="*60)
        
        # Process each test case
        for i, user_input in enumerate(test_cases, 1):
            print(f"\n📱 Test Case {i}:")
            success = llm.process_request(user_input)
            
            if success:
                print("✅ Request processed successfully!")
            else:
                print("❌ Request could not be processed")
        
        print(f"\n🎉 Simulation completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    simulate_user_interactions()