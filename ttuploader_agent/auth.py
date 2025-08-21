from __future__ import annotations
from typing import List, Dict
from time import time

RECOMMENDED_DOMAIN = ".tiktok.com"
RECOMMENDED_PATH = "/"

ESSENTIALS = ["sessionid"]  # pode adicionar mais se quiser


def build_cookies_list_from_sessionid(sessionid: str) -> List[Dict]:
    if not sessionid:
        raise ValueError("sessionid vazio")
    return [{
        "name": "sessionid",
        "value": sessionid,
        "domain": RECOMMENDED_DOMAIN,
        "path": RECOMMENDED_PATH,
        "expiry": int(time()) + 30*24*3600
    }]


def ensure_cookies_list(auth: dict) -> List[Dict]:
    """
    Normaliza cookies de auth:
    - Se cookies_list presente, usa.
    - Se sessionid presente, monta.
    - Senão, se cookies_path presente, a integração da lib usará direto.
    """
    cookies_list = auth.get("cookies_list")
    sessionid = auth.get("sessionid")
    if cookies_list:
        # garante que há sessionid
        if not any(c.get("name") == "sessionid" for c in cookies_list):
            raise ValueError("cookies_list não contém 'sessionid'")
        return cookies_list
    if sessionid:
        return build_cookies_list_from_sessionid(sessionid)
    return []  # vazio: a core usará cookies_path se existir
