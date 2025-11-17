import requests

BASE_URL = "https://api.modrinth.com/v2"

def get_mod_versions(modid: str, loader: str, game_version: str):    
    url = BASE_URL + f"/project/{modid}/version?loaders=['{loader}']&game_versions=['{game_version}']".replace("'", '"')
    
    res = requests.get(url)
    
    return res.json()

def get_latest_mod_version(modid: str, loader: str = "", game_version: str = ""):
    try:
        return True, get_mod_versions(modid, loader, game_version)[0]
    except IndexError:
        return False, "No version with these parameters."