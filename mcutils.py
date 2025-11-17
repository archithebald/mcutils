import click
import os
import importlib
import inspect

def add_cli_commands(cli: click.Group):
    commands_path = os.path.join(os.path.dirname(__file__), "commands")
    
    for file in os.listdir(commands_path):
        if not file.endswith(".py"): continue
        
        module = importlib.import_module(name=f"commands.{file.removesuffix('.py')}")

        for _, func in inspect.getmembers(module):
            if isinstance(func, click.core.Command):
                cli.add_command(func)

@click.group()
def cli():
    pass
    
if __name__ == "__main__":
    add_cli_commands(cli)
    cli()