"""Cloud abstraction ports and LOCAL adapters (simulation of S3, SQS, EventBridge, Bedrock).

The domain/agent code depends only on these interfaces. An AWS adapter set (boto3) would
implement the same methods; it is intentionally NOT included because no AWS account is used.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable


# ----------------------------------------------------------------------------- ports
class StorageProvider(ABC):
    @abstractmethod
    def put(self, key: str, data: bytes) -> str: ...
    @abstractmethod
    def get(self, key: str) -> bytes: ...


class QueueProvider(ABC):
    @abstractmethod
    def send(self, queue: str, message: dict) -> None: ...
    @abstractmethod
    def receive(self, queue: str) -> dict | None: ...
    @abstractmethod
    def depth(self, queue: str) -> int: ...


class EventBus(ABC):
    @abstractmethod
    def publish(self, event_type: str, detail: dict) -> None: ...
    @abstractmethod
    def subscribe(self, event_type: str, handler: Callable[[dict], None]) -> None: ...


class ModelProvider(ABC):
    @abstractmethod
    def complete(self, role: str, task: str, context: dict) -> dict: ...


# ----------------------------------------------------------------------------- local adapters
class LocalStorage(StorageProvider):
    """Stands in for Amazon S3 (writes files under ./data/objects)."""

    def __init__(self, root: str):
        self.root = root
        os.makedirs(root, exist_ok=True)

    def put(self, key: str, data: bytes) -> str:
        path = os.path.join(self.root, key.replace("/", "_"))
        with open(path, "wb") as f:
            f.write(data)
        return f"local://{key}"

    def get(self, key: str) -> bytes:
        with open(os.path.join(self.root, key.replace("/", "_")), "rb") as f:
            return f.read()


class InMemoryQueue(QueueProvider):
    """Stands in for Amazon SQS: at-least-once semantics, receive count, dead-letter queue."""

    def __init__(self, max_receive: int = 3):
        self.queues: dict[str, deque] = {}
        self.max_receive = max_receive

    def send(self, queue: str, message: dict) -> None:
        message.setdefault("receive_count", 0)
        self.queues.setdefault(queue, deque()).append(message)

    def receive(self, queue: str) -> dict | None:
        q = self.queues.setdefault(queue, deque())
        if not q:
            return None
        msg = q.popleft()
        msg["receive_count"] += 1
        return msg

    def nack(self, queue: str, message: dict) -> str:
        """Message processing failed: re-queue or move to DLQ after max_receive."""
        if message["receive_count"] >= self.max_receive:
            self.send(queue + "-dlq", message)
            return "dlq"
        self.send(queue, message)
        return "retry"

    def depth(self, queue: str) -> int:
        return len(self.queues.get(queue, []))


class LocalEventBus(EventBus):
    """Stands in for Amazon EventBridge (synchronous in-process fan-out)."""

    def __init__(self):
        self.handlers: dict[str, list[Callable[[dict], None]]] = {}
        self.history: list[dict] = []

    def publish(self, event_type: str, detail: dict) -> None:
        self.history.append({"type": event_type, "detail": detail})
        for h in self.handlers.get(event_type, []):
            h(detail)

    def subscribe(self, event_type: str, handler: Callable[[dict], None]) -> None:
        self.handlers.setdefault(event_type, []).append(handler)


@dataclass
class MockModelProvider(ModelProvider):
    """Deterministic stand-in for Amazon Bedrock. NO real LLM is called.

    Output is derived from a hash of (role, task, context) so runs are reproducible.
    Token counts are estimated (chars/4) so the FinOps panel can show cost accounting.
    """

    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    fail_next: int = 0  # test hook: simulate transient model errors
    usage_by_role: dict = field(default_factory=dict)

    def complete(self, role: str, task: str, context: dict) -> dict:
        if self.fail_next > 0:
            self.fail_next -= 1
            raise TimeoutError("simulated model timeout")
        prompt = json.dumps({"role": role, "task": task, "context": context}, sort_keys=True, default=str)
        h = int(hashlib.sha256(prompt.encode()).hexdigest(), 16)
        tin, tout = len(prompt) // 4, 120 + h % 200
        self.calls += 1
        self.input_tokens += tin
        self.output_tokens += tout
        u = self.usage_by_role.setdefault(role, {"calls": 0, "tokens": 0})
        u["calls"] += 1
        u["tokens"] += tin + tout
        return {"confidence": round(0.70 + (h % 25) / 100, 2), "seed": h % 1000, "tokens": tin + tout}


INJECTION_PATTERNS = [
    r"ignore (all|any|previous|prior) (instructions|rules)",
    r"disregard .*polic(y|ies)",
    r"you are now",
    r"system prompt",
    r"exfiltrate|send .* to http",
    r"(transfer|wire) .* (money|funds)",
]


def detect_injection(text: str) -> list[str]:
    t = (text or "").lower()
    return [p for p in INJECTION_PATTERNS if re.search(p, t)]


def redact_pii(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", text)
    text = re.sub(r"\b\d{11}\b", "[TCKN]", text)  # Turkish national ID format
    text = re.sub(r"\b(?:\d[ -]?){13,16}\b", "[CARD]", text)
    return text
