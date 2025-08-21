from __future__ import annotations
from typing import Any, Dict, List
from datetime import datetime
import time
import logging

from tiktok_uploader.upload import upload_video  # foco single video
from tiktok_uploader.auth import AuthBackend

from .models import UploadPayload, AgentResult
from .auth import ensure_cookies_list
from .utils import validate_tiktok_schedule, coerce_headless


def _build_auth_backend(auth: Dict) -> AuthBackend:
    """
    Preferimos cookies_list/sessionid. Se vazio, usamos cookies_path via AuthBackend.
    """
    cookies_list = ensure_cookies_list(auth)
    if cookies_list:
        return AuthBackend(cookies_list=cookies_list)
    cookies_path = auth.get("cookies_path")
    if cookies_path:
        return AuthBackend(cookies=cookies_path)
    raise ValueError(
        "Auth inválido: forneça cookies_list, sessionid, ou cookies_path")


def _build_proxy(proxy_cfg: Dict | None) -> Dict | None:
    if not proxy_cfg:
        return None
    # a lib aceita dict simples {'host','port'} e opcional user/pass
    p = {"host": proxy_cfg.get("host"), "port": proxy_cfg.get("port")}
    if proxy_cfg.get("user") and (proxy_cfg.get("pass") or proxy_cfg.get("pass_")):
        p["user"] = proxy_cfg.get("user")
        p["pass"] = proxy_cfg.get("pass") or proxy_cfg.get("pass_")
    return p


def _build_options(browser: str, webdriver_options: Dict | None):
    # hoje só usamos 'args' e user_agent; a lib aceita selenium options, mas manteremos simples
    # retornamos None (deixamos defaults da lib), ou podemos evoluir para construir ChromeOptions se necessário
    return None


def _do_upload_once(payload: UploadPayload, logger: logging.Logger) -> Dict[str, Any]:
    warnings: List[str] = []
    headless, headless_w = coerce_headless(payload.browser, payload.headless)
    warnings.extend(headless_w)

    schedule_dt = None
    if payload.publish_at:
        # publish_at já vem UTC
        validate_tiktok_schedule(payload.publish_at)
        schedule_dt = payload.publish_at

    auth = _build_auth_backend(payload.auth.model_dump())
    proxy = _build_proxy(payload.proxy.model_dump() if payload.proxy else None)
    options = _build_options(payload.browser, payload.webdriver_options.model_dump(
    ) if payload.webdriver_options else None)

    perms = payload.permissions.model_dump() if payload.permissions else {}
    # defaults: True na lib; só passamos se usuário explicitou? Aqui passaremos se vierem definidos
    comment = perms.get("comment", None)
    duet = perms.get("duet", None)
    stitch = perms.get("stitch", None)

    logger.info("Iniciando upload...")

    upload_video(
        video=payload.video,
        description=payload.description or "",
        auth=auth,
        schedule=schedule_dt,              # datetime em UTC ou None
        comment=comment if comment is not None else True,
        duet=duet if duet is not None else True,
        stitch=stitch if stitch is not None else True,
        product_id=payload.product_id,
        cover=payload.cover,
        proxy=proxy,
        browser=payload.browser,
        headless=headless,
        options=options
    )

    return {"warnings": warnings}


def upload_with_retries(payload: UploadPayload, logger: logging.Logger) -> AgentResult:
    attempts = 0
    last_err: Exception | None = None
    for delay in [0] + payload.backoff_seconds[: max(0, payload.retries - 1)]:
        if delay > 0:
            logger.info(f"Aguardando {delay}s para nova tentativa...")
            time.sleep(delay)
        attempts += 1
        try:
            result = _do_upload_once(payload, logger)
            return AgentResult(status="ok", upload_id=None, attempts=attempts, warnings=result.get("warnings", []))
        except Exception as e:
            last_err = e
            logger.error(f"Tentativa {attempts} falhou: {e}")
            # Heurística simples: prosseguir até esgotar
            continue
    return AgentResult(status="error", code="UPLOAD_FAILED", message=str(last_err) if last_err else "unknown", attempts=attempts)
