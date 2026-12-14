"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Toronto")


@dataclass(frozen=True)
class Config:
    stm_api_key: str
    addr: str
    port: int

    def __repr__(self) -> str:
        key = "<set>" if self.stm_api_key else "<unset>"
        return f"Config(stm_api_key={key}, addr={self.addr!r}, port={self.port})"


def load_config(env: Mapping[str, str]) -> Config:
    return Config(
        stm_api_key=env.get("STM_API_KEY", "").strip(),
        addr=env.get("MTL_ADDR", "0.0.0.0"),
        port=int(env.get("MTL_PORT", "8080")),
    )
