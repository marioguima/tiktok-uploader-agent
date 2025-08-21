from __future__ import annotations
from typing import Literal, Optional, List, Dict
from pydantic import BaseModel, Field, field_validator
from datetime import datetime

Browser = Literal["chrome", "safari", "chromium", "edge", "firefox"]


class PermissionSet(BaseModel):
    comment: Optional[bool] = None
    duet: Optional[bool] = None
    stitch: Optional[bool] = None


class ProxyConfig(BaseModel):
    host: str
    port: str
    user: Optional[str] = None
    pass_: Optional[str] = Field(default=None, alias="pass")

    def to_driver_dict(self) -> Dict[str, str]:
        d = {"host": self.host, "port": self.port}
        if self.user and self.pass_:
            d["user"] = self.user
            d["pass"] = self.pass_
        return d


class WebDriverOptions(BaseModel):
    # mínimo: args e user_agent
    args: Optional[List[str]] = None
    user_agent: Optional[str] = None


class AuthInput(BaseModel):
    cookies_path: Optional[str] = None
    cookies_list: Optional[List[Dict]] = None
    sessionid: Optional[str] = None

    @field_validator("cookies_list")
    @classmethod
    def ensure_sessionid_present(cls, v, values):
        # não obrigamos aqui, validaremos depois na core
        return v


class UploadPayload(BaseModel):
    video: str
    description: str = ""
    permissions: Optional[PermissionSet] = None
    publish_at: Optional[datetime] = None  # UTC ISO8601
    cover: Optional[str] = None
    product_id: Optional[str] = None

    auth: AuthInput
    browser: Browser = "chrome"
    headless: bool = False
    proxy: Optional[ProxyConfig] = None
    webdriver_options: Optional[WebDriverOptions] = None

    retries: int = 3
    backoff_seconds: List[int] = [2, 5, 10]
    log_json: bool = True


class AgentResult(BaseModel):
    status: Literal["ok", "error"]
    upload_id: Optional[str] = None
    attempts: Optional[int] = None
    warnings: Optional[List[str]] = None
    code: Optional[str] = None
    message: Optional[str] = None
