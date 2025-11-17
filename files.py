import os
import zipfile
import tomllib
import tempfile
import shutil
import requests
import click

CHUNK_SIZE = 8192

def get_mods(directory: str | os.PathLike, profile: str):
    """Get mods metadata."""
    
    mods = []
    
    mods_path = os.path.join(directory, "mods", profile)
    with tempfile.TemporaryDirectory() as temp_dir:
        for file in os.listdir(mods_path):
            if not file.endswith(".jar"):
                continue
            
            toml_data = None
            toml_name = None
            jar_path = os.path.join(mods_path, file)
            
            try:
                with zipfile.ZipFile(jar_path) as zfile:
                    for name in zfile.namelist():
                        if name.endswith(".toml"):
                            toml_name = name
                            zfile.extract(name, temp_dir)
                            break
            except zipfile.BadZipFile:
                continue
                    
            if toml_name == None:
                continue
                    
            toml_file = os.path.join(temp_dir, toml_name)
                    
            with open(toml_file, "r") as f:
                toml_data = tomllib.loads(f.read())
                    
            mod = toml_data["mods"][0]
            mods.append({
                "modId": mod["modId"], 
                "version": mod["version"],
                "displayName": mod["displayName"],
                "fileName": file 
            })
                    
    return mods

def delete_mod(directory: str | os.PathLike, fileName: str):
    file_path = os.path.join(directory, "mods", fileName)
    
    try:
        os.remove(file_path)
        return True
    except OSError as e:
        return str(e)
    
def download_mod(download_link: str, minecraft_dir: str | os.PathLike, profile: str | None):
    file_name = download_link.split("/")[-1]
    target_path = None
    
    if profile == None:
        target_path = os.path.join(minecraft_dir, "mods", file_name)
    else:
        target_path = os.path.join(minecraft_dir, "mods", profile, file_name)

    with tempfile.TemporaryFile() as temp_file:
        res = requests.get(download_link, stream=True)
        
        total_size = int(res.headers.get('content-length', 0))
        downloaded_chunks = 0
        
        click.echo("Starting download..")
        
        for chunk in res.iter_content(chunk_size=CHUNK_SIZE):
            temp_file.write(chunk)
            downloaded_chunks += CHUNK_SIZE

            percentage = round(downloaded_chunks / total_size, 2) * 100
            
            click.echo(f"{percentage}%/100%")            
            
        click.echo("Download completed!")
        
        temp_file.seek(0)
        
        with open(target_path, "wb") as f_out:
            shutil.copyfileobj(temp_file, f_out)

        click.echo(f"File saved to: {target_path}")