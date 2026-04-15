
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto


class ResultStatus(Enum):
    SUCCESS = auto()
    FAILED = auto()
    TIMEOUT = auto()
    ABORTED = auto()


@dataclass
class CommandModel:
    command: str
    working_dir: str = "."
    timeout: float = 30.0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ResultModel:
    command: str
    stdout: str = ""
    stderr: str = ""
    exit_code: int = -1
    status: ResultStatus = ResultStatus.FAILED
    execution_ms: float = 0.0
    started_at: datetime = field(default_factory=datetime.now)
    finished_at: datetime = field(default_factory=datetime.now)