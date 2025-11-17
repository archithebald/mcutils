import click
import modrinth
import minecraft_launcher_lib
import os

from json import JSONDecodeError
from utils import show_params

from modrinth_addons import get_latest_mod_version
from commands.profiles import get_profile_metadata

from numerize.numerize import numerize

from files import get_mods, delete_mod, download_mod

@click.command()
@click.argument("name")
def search_mod(name: str):
    """Search mods from modrinth with query."""
    
    search = modrinth.Projects.Search(query=name)
    
    for hit in search.hits:
        click.echo(f"{hit.name} (Id: {hit.id})")
    
@click.command()
@click.argument("modid")
def get_mod(modid: str):
    """Get mod from modrinth by using id."""
    
    try:
        mod = modrinth.Projects.ModrinthProject(modid)
    except JSONDecodeError:
        click.echo("Mod doesn't exist.")
        return
    
    params = {
        "Name": mod.name,
        "Downloads": numerize(mod.downloads),
        "Url": f"https://modrinth.com/mod/{mod.slug}",
        "Description": mod.desc,
        "Categories": mod.categories,
        "Discord": mod.discordURL,
        "ClientSide": mod.isClientSide(),
        "ServerSide": mod.serverSide,
        "Wiki": mod.wikiURL,
    }
    
    show_params(params)
    
@click.command()
@click.argument("profile")
def list_mods(profile: str):
    """Get installed mods in a profile mods folder."""
    
    if not os.path.exists(os.path.join(minecraft_launcher_lib.utils.get_minecraft_directory(), "mods", profile)):
        click.echo("Profile doesn't exist.")
        return
    
    installed_mods = get_mods(minecraft_launcher_lib.utils.get_minecraft_directory(), profile)
    
    click.echo("\n".join([f"{mod['displayName']} ({mod['fileName']})" for mod in installed_mods]))
   
@click.command()
@click.argument("file")
def remove_mod(file: str):
    """Remove mod from .minecraft mods folder."""
    success = delete_mod(minecraft_launcher_lib.utils.get_minecraft_directory(), file)

    if success == True:
        click.echo(f"{file} was deleted successfully.")
    else:
        click.echo(f"An error occured deleting {file}\n{success}")
   
@click.command()
@click.argument("modid")
@click.option("--profile", default=None, prompt="Profile")
def add_mod(modid: str, profile: str | None):
    # Install mod dependencies too !!!
    # Check for any installing mod if it doesn't exist already !
    
    """Install mod."""
    
    mod = modrinth.Projects.ModrinthProject(modid)

    profile_metadata = get_profile_metadata(profile)
    if profile_metadata == None: return
    
    success, latest = get_latest_mod_version(modid, profile_metadata["loader"], profile_metadata["game_version"])
    
    if not success:
        click.echo(latest)
        return
    
    version = modrinth.Versions.ModrinthVersion(mod, latest["id"])

    download = version.getDownload(version.getFiles()[0])
    
    download_mod(download, minecraft_launcher_lib.utils.get_minecraft_directory(), profile)