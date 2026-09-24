#!/usr/bin/env python3
"""
Complete MCP demo - server with CLI testing
"""
from mcp.server.fastmcp import FastMCP

# Create the MCP server
mcp = FastMCP("Complete Demo")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers together."""
    return a * b

@mcp.tool()
def greet(name: str, style: str = "friendly") -> str:
    """Generate a greeting message."""
    styles = {
        "friendly": f"Hello there, {name}! Hope you're having a great day! 😊",
        "formal": f"Good day, {name}. I trust you are well.",
        "casual": f"Hey {name}! What's up?",
        "enthusiastic": f"WOW! Hi {name}! So excited to meet you! 🎉"
    }
    return styles.get(style, styles["friendly"])

@mcp.resource("info://demo")
def demo_info() -> str:
    """Information about this MCP demo."""
    return "This is a demonstration of the Model Context Protocol (MCP) with Python. It shows tools, resources, and prompts working together."

@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting for someone."""
    return f"Welcome to the MCP demo, {name}! This resource was dynamically generated just for you."

@mcp.prompt()
def write_email(recipient: str, topic: str, tone: str = "professional") -> str:
    """Generate an email writing prompt."""
    return f"Please write a {tone} email to {recipient} about {topic}. Make it clear, concise, and appropriate for the context."

@mcp.prompt()
def code_review(language: str, complexity: str = "intermediate") -> str:
    """Generate a code review prompt."""
    return f"Please review this {language} code at an {complexity} level. Focus on best practices, potential bugs, performance, and maintainability."

def demo_direct():
    """Test the server functions directly (not using MCP protocol)"""
    print("🚀 Direct Function Demo")
    print("=" * 40)
    
    print("\n🔧 Testing tools directly:")
    print(f"add(15, 27) = {add(15, 27)}")
    print(f"multiply(6, 7) = {multiply(6, 7)}")
    print(f"greet('Alice', 'enthusiastic') = {greet('Alice', 'enthusiastic')}")
    
    print("\n📚 Testing resources directly:")
    print(f"demo_info() = {demo_info()}")
    print(f"get_greeting('Developer') = {get_greeting('Developer')}")
    
    print("\n💬 Testing prompts directly:")
    print(f"write_email('team', 'project update') = {write_email('team', 'project update')}")
    print(f"code_review('Python', 'advanced') = {code_review('Python', 'advanced')}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        # Run direct demo
        demo_direct()
    else:
        # Run as MCP server
        print("🌟 MCP Server starting...")
        print("Connect using MCP-compatible clients!")
        print("Or run 'python demo.py demo' for direct testing")
        mcp.run(transport="stdio")