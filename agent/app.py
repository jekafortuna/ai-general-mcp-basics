import asyncio
import json
import os

from mcp import Resource
from mcp.types import Prompt

from agent.mcp_client import MCPClient
from agent.openai_client import OpenAIClient
from agent.models.message import Message, Role
from agent.prompts import SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()


# https://remote.mcpservers.org/fetch/mcp
# Pay attention that `fetch` doesn't have resources and prompts

async def main():
    #TODO:
    # 1. Create MCP client and open connection to the MCP server (use `async with {YOUR_MCP_CLIENT} as mcp_client`),
    #    mcp_server_url="http://localhost:8005/mcp"
    # 2. Get Available MCP Resources and print them
    # 3. Get Available MCP Tools, assign to `tools` variable, print tool as well
    # 4. Create OpenAIClient:
    #       - api_key=os.getenv("OPENAI_API_KEY")
    #       - model="gpt-4o"
    #       - tools=tools
    #       - mcp_client=mcp_client
    # 5. Create list with messages and add there SYSTEM_PROMPT with instructions to LLM
    # 6. Add to messages Prompts from MCP server as User messages
    # 7. Create console chat (infinite loop + ability to exit from chat + preserve message history after the call to OpenAIClient client)

    mcp_server_url = "http://localhost:8005/mcp"
    async with MCPClient(mcp_server_url) as mcp_client:
        print("=== Available MCP Resources ===")
        resources = await mcp_client.get_resources()
        for resource in resources:
            print(f" - {resource}")
        print()

        print("=== Available MCP Tools ===")
        tools = await mcp_client.get_tools()
        for tool in tools:
            print(f"- {tool}")
        print()

        open_client = OpenAIClient(
            api_key=os.getenv("OPENAI_API_KEY"),
            model="gpt-4o",
            tools=tools,
            mcp_client=mcp_client
        )

        messages = [
            Message(
                role=Role.SYSTEM,
                content=SYSTEM_PROMPT
            )
        ]

        prompts = await mcp_client.get_prompts()
        if prompts:
            print("=== Available MCP Prompts ===")
            for prompt in prompts:
                print(f"- {prompt.name}: {prompt.description}")
                # Get the prompt message and add it to messages
                prompt_message = await mcp_client.get_prompt(prompt.name)
                if prompt_message:
                    messages.append(
                        Message(
                            role=Role.USER,
                            content=prompt_message
                        )
                    )
            print()

        while True:
            user_input = input("Insert your question> ").strip()

            if user_input.lower() == "exit":
                print("Exiting the chat. Goodbye!")
                break

            messages.append(
                Message(
                    role=Role.USER,
                    content=user_input
                )
            )

            result = await open_client.get_completion(messages)
            messages.append(result)

            print(f"Assistant: {result}")

            print("=" * 100)
            print()


if __name__ == "__main__":
    asyncio.run(main())
