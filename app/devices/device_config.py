"""Illustrative devices for the initial simulated network."""

devices = [
    {
        "name": "Router 1",
        "ip": "192.168.1.1",
        "type": "router",
        "status": "online",
        "latency_ms": 4.2,
        "tcp_port": 443,
    },
    {
        "name": "Switch 1",
        "ip": "192.168.1.2",
        "type": "switch",
        "status": "online",
        "latency_ms": 2.6,
        "tcp_port": 22,
    },
    {
        "name": "Server 1",
        "ip": "192.168.1.10",
        "type": "server",
        "status": "online",
        "latency_ms": 7.8,
        "tcp_port": 443,
    },
    {
        "name": "Server 2",
        "ip": "192.168.1.11",
        "type": "server",
        "status": "online",
        "latency_ms": 18.0,
        "tcp_port": 22,
    },
    {
        "name": "Workstation 1",
        "ip": "192.168.1.20",
        "type": "workstation",
        "status": "online",
        "latency_ms": 9.3,
        "tcp_port": 3389,
    },
]
