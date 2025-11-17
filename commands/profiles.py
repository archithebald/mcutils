import os
import shutil
import click
import minecraft_launcher_lib
import json

def get_profile_metadata(profile: str):
    meta_data = None
    dir_path = minecraft_launcher_lib.utils.get_minecraft_directory()
    path = os.path.join(dir_path, "mods", profile)

    if not os.path.exists(os.path.join(minecraft_launcher_lib.utils.get_minecraft_directory(), "mods", profile)):
        click.echo("Profile doesn't exist.")
        return

    with open(os.path.join(path, "meta.json"), "r") as f:
        meta_data = json.load(f)
        return meta_data
    
    return None

@click.command()
@click.option("--name", prompt="Profile name")
@click.option("--game_version", prompt="Profile game version", default=minecraft_launcher_lib.utils.get_latest_version()["release"])
@click.option("--loader", prompt="Loader (forge, neoforge, fabric)")
def create_profile(name: str, game_version: str, loader: str):
    dir_path = minecraft_launcher_lib.utils.get_minecraft_directory()
    profile_path = os.path.join(dir_path, "mods", name)
    
    dump_data = {
        "name": name,
        "game_version": game_version,
        "loader": loader
    }
    
    if os.path.exists(profile_path):
       click.echo("Profile already exists.")
       return
    try:
        os.mkdir(profile_path)
        
        with open(os.path.join(profile_path, "meta.json"), "w") as f:
            json.dump(dump_data, f)
        
        click.echo("Profile created!")
    except Exception as e:
        click.echo(str(e))
        return
    
@click.command()
@click.argument("name")
def delete_profile(name: str):
    dir_path = minecraft_launcher_lib.utils.get_minecraft_directory()
    profile_path = os.path.join(dir_path, "mods", name)
    
    if not os.path.exists(profile_path):
       click.echo("Profile doesn't exist.")
       return
    try:
        shutil.rmtree(profile_path)
        click.echo("Profile deleted!")
    except Exception as e:
        click.echo(str(e))
        return
    
@click.command()
def list_profiles():
    dir_path = minecraft_launcher_lib.utils.get_minecraft_directory()
    mods_path = os.path.join(dir_path, "mods")
    
    profiles = []
    
    for dir in os.listdir(mods_path):
        path = os.path.join(mods_path, dir)
        
        if not os.path.isdir(path): continue
        
        meta_data = get_profile_metadata(dir)
        
        profiles.append({"name": meta_data["name"], "game_version": meta_data["game_version"], "loader": meta_data["loader"]})
        
    click.echo('\n'.join([f'{profile["name"]} ({profile["loader"]} {profile["game_version"]})' for profile in profiles]))