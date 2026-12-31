"""Offline contract for an optional presence service. No network or workstation imports."""

from dataclasses import dataclass
import time
from uuid import UUID, uuid4

TTL_SECONDS = 90


def _identifier(value):
    if type(value) is not str or str(UUID(value)) != value or UUID(value).version != 4:
        raise ValueError("需要独立生成的登记编号")
    return value


@dataclass(frozen=True)
class Presence:
    node: str
    protocol: int = 1

    def payload(self):
        if type(self.protocol) is not int or self.protocol != 1:
            raise ValueError("未知登记协议")
        return {"node": _identifier(self.node), "protocol": 1}

    @classmethod
    def parse(cls, data):
        if type(data) is not dict or set(data) != {"node", "protocol"}:
            raise ValueError("拒绝额外字段")
        return cls(**data).payload()


class Directory:
    """Local simulation. Owner is supplied by the simulated authenticated context."""

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.bindings = {}
        self.expires = {}

    def bind(self, owner):
        node = str(uuid4())
        self.bindings[node] = _identifier(owner)
        return node

    def check(self, owner, node):
        if self.bindings.get(node) != _identifier(owner):
            raise PermissionError("登记无效")

    def heartbeat(self, owner, data):
        node = Presence.parse(data)["node"]
        self.check(owner, node)
        self.expires[node] = self.clock() + TTL_SECONDS

    def online(self, owner, node):
        self.check(owner, node)
        return node in self.expires and self.expires[node] > self.clock()

    def revoke(self, owner, node):
        self.check(owner, node)
        del self.bindings[node]
        self.expires.pop(node, None)


def preview():
    # Only synthetic identifiers. No machine fingerprint or tool account.
    directory = Directory()
    owner = str(uuid4())
    node = directory.bind(owner)
    data = Presence(node).payload()
    directory.heartbeat(owner, data)
    result = dict(
        simulation=True,
        networkRequests=0,
        exampleHeartbeat=data,
        expirySeconds=TTL_SECONDS,
        simulatedOnline=directory.online(owner, node),
    )
    directory.revoke(owner, node)
    return result
