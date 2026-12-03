"""MCP server exposing images.py as the tools search_photos and generate_image."""
from mcp.server.mcpserver import MCPServer

import images

server = MCPServer("slide-images")


@server.tool()
def search_photos(query: str, count: int = 3, orientation: str = "landscape") -> list[dict]:
    """Search high-resolution photos and download them. English queries work best.
    orientation: landscape, portrait or square. Returns local path, credit and size."""
    return images.search(query, count, orientation)


@server.tool()
def generate_image(prompt: str, aspect_ratio: str = "16:9") -> str:
    """Generate an image with Gemini and return the saved file path. Billed to the user's key."""
    return images.generate(prompt, aspect_ratio)


if __name__ == "__main__":
    server.run()
