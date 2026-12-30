"""Discover conventional paths without walking source trees or following links."""

import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from lifeboat.config import SAFE_PATH, Config

LIMIT = 512 * 1024
DOC_DIRS = ("", ".github", "docs", "docs/dev", "docs/community")
TEST_DIRS = (
    "test",
    "tests",
    "spec",
    "src/test",
    "src/tests",
    "test_suite/tests",
    "__tests__",
)
TEST_NAME = re.compile(
    r"(?:.+_test\.go|test(?:_.+)?\.py|.+_test\.py|(?:.+\.)?(?:test|spec)\.[cm]?[jt]sx?)"
)
DOCUMENT = re.compile(
    r"(readme|contributing|security|release|releasing|release[-_]?(?:process|checklist)|testing|development|hacking)(?:\.(?:md|rst|txt|rdoc|adoc|markdown))?"
)
LICENSE = re.compile(
    r"(?:(?:licen[cs]e|copying)(?:[-.](?:mit|apache|bsd|mpl|gpl|apache-2\.0))?|mit-license|unlicense)(?:\.(?:txt|md|rst))?"
)


@dataclass(frozen=True)
class Entry:
    role: str
    path: str
    text: str = ""
    problem: str = ""


def _role(directory: str, name: str) -> str | None:
    if not directory:
        if LICENSE.fullmatch(name):
            return "license"
        if TEST_NAME.fullmatch(name):
            return "tests"
    if directory in DOC_DIRS and (match := DOCUMENT.fullmatch(name)):
        stem = match[1]
        if stem == "readme":
            return None if directory else "readme"
        if stem.startswith("releas"):
            return "release"
        if stem in ("contributing", "security"):
            return stem
        return "guide"
    return None


def _linked(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _inspect(root: Path, relative: str, role: str, directory: bool) -> Entry | None:
    path = root
    try:
        for part in relative.split("/"):
            path = path / part
            info = path.lstat()
            if _linked(info):
                return Entry(role, relative, problem="link skipped")
        if directory:
            return Entry(role, relative) if stat.S_ISDIR(info.st_mode) else None
        if not stat.S_ISREG(info.st_mode):
            return Entry(role, relative, problem="not a regular file")
        if role == "tests":
            return Entry(role, relative)
        if role in ("license", "security"):
            return Entry(role, relative) if info.st_size else None
        flags = (
            os.O_RDONLY
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_NONBLOCK", 0)
            | getattr(os, "O_BINARY", 0)
        )
        with os.fdopen(os.open(path, flags), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                return Entry(role, relative, problem="not a regular file")
            data = stream.read(LIMIT + 1)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError:
        return Entry(role, relative, problem="unreadable")
    if len(data) > LIMIT:
        return Entry(role, relative, problem="over 512 KiB")
    if b"\0" in data:
        return Entry(role, relative, problem="unsupported binary document")
    text = data.decode("utf-8", errors="replace")
    return Entry(role, relative, text) if text.strip() else None


def inventory(root: Path, config: Config) -> list[Entry]:
    excluded = tuple(p.lower() for p in config.exclude)
    entries = []
    text_size = 0

    def ignored(path: str) -> bool:
        return any(path == p or path.startswith(p + "/") for p in excluded)

    def add(relative: str, role: str, directory: bool = False) -> None:
        nonlocal text_size
        if len(entries) >= 2048:
            raise ValueError("too many matching paths. Scan a smaller project root")
        if not ignored(relative.lower()):
            item = _inspect(root, relative, role, directory)
            if not item and role == "guide" and relative in config.guides:
                item = Entry(
                    role, relative, problem="configured guide missing or empty"
                )
            if item:
                text_size += len(item.text)
                if text_size > 4 * 1024 * 1024:
                    raise ValueError(
                        "documentation exceeds 4M characters. Exclude large files"
                    )
                entries.append(item)

    for directory in DOC_DIRS:
        if directory and ignored(directory):
            continue
        if directory:
            folder = _inspect(root, directory, "folder", True)
            if not folder or folder.problem:
                if folder:
                    entries.append(folder)
                continue
        try:
            with os.scandir(root / directory) as children:
                for child in children:
                    if SAFE_PATH.fullmatch(child.name) and (
                        role := _role(directory, child.name.lower())
                    ):
                        add(str(PurePosixPath(directory, child.name)), role)
        except OSError:
            if not directory:
                raise
            entries.append(Entry("folder", directory, problem="directory unreadable"))

    for path in TEST_DIRS:
        add(path, "tests", True)
    for path in config.guides:
        if not any(
            e.path == path and e.role in {"readme", "contributing", "guide"}
            for e in entries
        ):
            if ignored(path.lower()):
                raise ValueError("an extra guide is excluded by the scan policy")
            add(path, "guide")
    return sorted(entries, key=lambda entry: entry.path)
