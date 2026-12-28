"""请求体 Pydantic 模型。"""

from typing import Any, Optional

from pydantic import BaseModel, Field


class SessionCreateBody(BaseModel):
    package: str
    mode: str = "frida"
    options: Optional[dict[str, Any]] = None


class AgreedBody(BaseModel):
    agreed: bool
    source: str = "manual"


class ModuleBody(BaseModel):
    module: str
    enable: Optional[bool] = None
    enabled: Optional[bool] = None


class TapBody(BaseModel):
    x: float
    y: float
    serial: Optional[str] = ""


class KeyBody(BaseModel):
    keycode: str = "KEYCODE_BACK"
    serial: Optional[str] = ""


class SdkRulesBody(BaseModel):
    rules: list[dict[str, Any]] = Field(default_factory=list)
