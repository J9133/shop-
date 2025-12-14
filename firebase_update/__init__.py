from requests import post, put, patch, delete
import urllib.request
import json

def get_id_token(api_key: str, email: str, password: str) -> str:
    auth_url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True
    }
    response = post(auth_url, json=payload)
    return response.json()["idToken"]


def read(base_url: str, id_token: str, path: str = '') -> dict:
    url = f"{base_url}{path}.json?auth={id_token}" if path else f"{base_url}.json?auth={id_token}"
    with urllib.request.urlopen(url) as response:
        return json.loads(response.read().decode())


def creat(base_url: str, id_token: str, path: str, data: dict) -> None:
    url = f"{base_url}{path}.json?auth={id_token}"
    patch(url, json=data)


def update(base_url: str, id_token: str, path: str, data: dict) -> None:
    url = f"{base_url}{path}.json?auth={id_token}"
    patch(url, json=data)


def dele(base_url: str, id_token: str, path: str) -> None:
    url = f"{base_url}{path}.json?auth={id_token}"
    delete(url)


def i1_func(path: str) -> str:
    return '' if path == '/' else '/' + path


def i2_func(data) -> object:
    try:
        return json.loads(data)
    except:
        try:
            return int(data)
        except:
            return data
