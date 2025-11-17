import click

def show_params(params: list):
    click.echo("\n".join([f"{key}: {value}" for key,value in params.items()]))