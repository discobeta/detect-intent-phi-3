import asyncio
import click
import logging
import sys
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.markdown import Markdown
from rich.logging import RichHandler
from dotenv import load_dotenv

from .agent import ConversationalAgent

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)]
)

logger = logging.getLogger(__name__)
console = Console()


def print_welcome():
    welcome_text = """
# 🤖 Local Intent Detection Agent

Welcome! I'm your conversational assistant for managing clients and projects.

## What I can help you with:

**Client Management:**
- Create new clients
- Update client information
- Delete clients
- Search for clients

**Project Management:**
- Create new projects
- Update project details
- Delete projects
- Search for projects

Just tell me what you'd like to do in natural language!

Type 'help' for more information or 'exit' to quit.
"""
    console.print(Panel(Markdown(welcome_text), title="Welcome", border_style="blue"))


async def chat_loop(agent: ConversationalAgent):
    print_welcome()
    
    while True:
        try:
            user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")
            
            if user_input.lower() in ['exit', 'quit', 'bye']:
                console.print("\n[yellow]Goodbye! Have a great day![/yellow]")
                break
            
            with console.status("[bold green]Thinking...", spinner="dots"):
                response = await agent.process_message(user_input)
            
            console.print(f"\n[bold green]Agent:[/bold green] {response}")
            
        except KeyboardInterrupt:
            console.print("\n\n[yellow]Interrupted. Goodbye![/yellow]")
            break
        except Exception as e:
            logger.error(f"Error in chat loop: {e}")
            console.print(f"\n[red]Error: {str(e)}[/red]")


@click.command()
@click.option('--debug', is_flag=True, help='Enable debug logging')
@click.option('--model', default=None, help='Ollama model to use (default: phi3:mini)')
@click.option('--host', default=None, help='Ollama host URL (default: http://localhost:11434)')
def main(debug: bool, model: str, host: str):
    if debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    if model:
        import os
        os.environ['OLLAMA_MODEL'] = model
    
    if host:
        import os
        os.environ['OLLAMA_HOST'] = host
    
    agent = ConversationalAgent()
    
    try:
        asyncio.run(run_agent(agent))
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


async def run_agent(agent: ConversationalAgent):
    try:
        console.print("[bold green]Initializing agent...[/bold green]")
        await agent.initialize()
        console.print("[bold green]Agent ready![/bold green]\n")
        
        await chat_loop(agent)
        
    finally:
        console.print("\n[dim]Cleaning up...[/dim]")
        await agent.cleanup()


if __name__ == "__main__":
    main()