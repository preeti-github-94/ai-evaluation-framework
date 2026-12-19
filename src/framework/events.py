"""One JSON object per diagnostic line, scoped to a single invocation."""

import json
from datetime import datetime, timezone
from typing import TextIO
from uuid import uuid4


class RunEvents:
    def __init__(self, stream: TextIO) -> None:
        self.stream = stream
        self.run_id = uuid4().hex
        self.verbose = False
        self.stage = "arguments"

    def emit(self, event: str, *, level: str = "INFO", **fields: object) -> None:
        if level == "INFO" and not self.verbose:
            return
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "event": event,
            "run_id": self.run_id,
            "stage": self.stage,
            **fields,
        }
        print(json.dumps(record), file=self.stream)
