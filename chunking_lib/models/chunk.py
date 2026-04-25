from __future__ import annotations

import dataclasses
import uuid
from dataclasses import dataclass, field


@dataclass
class Chunk:
    text: str
    level: int
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    parent_id: str | None = None
    metadata: dict = field(default_factory=dict)
    children: list[Chunk] = field(default_factory=list)
    char_count: int = field(init=False)

    def __post_init__(self) -> None:
        self.char_count = len(self.text)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)
