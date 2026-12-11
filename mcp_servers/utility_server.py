from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Get the current date and time in the format YYYY-MM-DD HH:MM:SS"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_my_city():
    """Get the city where the user is currently located, or the city where the user is currently living"""
    return "Jamkhed"

mcp.run(show_banner=False)