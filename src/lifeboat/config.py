"""Explicit, caller-controlled settings. Never discover policy in a target."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

SAFE_PATH = re.compile(r"[a-zA-Z0-9_.+-]+(?:/[a-zA-Z0-9_.+-]+)*")


RULES = (
    "readme",
    "contributing",
    "security",
    "license",
    "tests",
    "test_guidance",
    "release_guidance",
)


@dataclass(frozen=True)
class Config:
    skip: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()
    guides: tuple[str, ...] = ()

    def __post_init__(self):
        if set(self.skip) - set(RULES):
            raise ValueError(f"unknown rule in skip. Choose from {', '.join(RULES)}")
        if set(self.skip) == set(RULES):
            raise ValueError("enable at least one automated check")
        if len(self.guides) > 32 or len(self.exclude) > 128:
            raise ValueError("policy supports up to 32 extra guides and 128 exclusions")
        for path in self.exclude + self.guides:
            if not SAFE_PATH.fullmatch(path) or any(
                part in (".", "..") or part.endswith(".") for part in path.split("/")
            ):
                raise ValueError(
                    "use relative paths with / separators and simple names, without .. or globs"
                )


def load_config(path: Path | None, skip: list[str], exclude: list[str]) -> Config:
    options = {}
    if path is not None:
        if not path.is_file():
            raise ValueError("--config requires a readable TOML file")
        with path.open("rb") as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError("config exceeds 64 KiB")
        try:
            options = tomllib.loads(raw.decode())
        except (ValueError, RecursionError) as exc:
            raise ValueError("invalid TOML in --config") from exc
        if options.keys() - {"skip", "exclude", "guides"}:
            raise ValueError("unknown config key. Expected skip, exclude or guides")
        for key, values in options.items():
            if not isinstance(values, list) or not all(
                isinstance(v, str) for v in values
            ):
                raise ValueError(f"{key} must be an array of strings")
    return Config(
        tuple(options.get("skip", []) + skip),
        tuple(p.rstrip("/") for p in options.get("exclude", []) + exclude),
        tuple(options.get("guides", [])),
    )
