import click
import minecraft_launcher_lib
import modrinth

from utils import show_params

from modrinth_addons import get_latest_mod_version

@click.command()
def get_versions():
    """Get all minecraft versions in .minecraft."""
    
    versions = minecraft_launcher_lib.utils.get_installed_versions(minecraft_launcher_lib.utils.get_minecraft_directory())
    
    click.echo(f"You have {len(versions)} versions installed\n")
    
    for version in versions:
        click.echo(f"{version['id']}")
   
@click.command()
@click.argument("modid")
@click.argument("game_version")
@click.argument("loader")
def get_latest_version(modid: str, game_version: str, loader: str):
    success, latest = get_latest_mod_version(modid, loader, game_version)

    if not success:
        click.echo(latest)
        return

    version = modrinth.Versions.ModrinthVersion(modrinth.Projects.ModrinthProject(modid), latest["id"])

    params = {
        "Game Versions": version.gameVersions,
        "Loaders": version.loaders,
        "Version Number": version.versionNumber,
        "Date Published": version.datePublished,
        "Version Id": latest["id"]
    }

    show_params(params)