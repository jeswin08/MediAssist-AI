import ipaddress
import socket
from time import monotonic

import httpx
import trafilatura

from app.core.config import get_settings


def fetch(url: str) -> str:
    target = httpx.URL(url)
    if (
        target.scheme not in {"http", "https"}
        or target.port
        or target.userinfo
        or not target.host
    ):
        raise ValueError("Invalid URL")
    addresses = [
        ipaddress.ip_address(item[4][0])
        for item in socket.getaddrinfo(target.host, None, type=socket.SOCK_STREAM)
    ]
    if not addresses or any(
        not ip.is_global
        or ip.is_multicast
        or ip.is_reserved
        or getattr(ip, "ipv4_mapped", None)
        for ip in addresses
    ):
        raise ValueError("Non-public URL")
    # Pin the validated address for this connection. Keep TLS verification on the original hostname.
    pinned = target.copy_with(host=str(addresses[0]))
    start = monotonic()
    data = bytearray()
    with httpx.Client(trust_env=False, timeout=8, follow_redirects=False) as client:
        with client.stream(
            "GET",
            pinned,
            headers={"Host": target.netloc.decode(), "Accept-Encoding": "identity"},
            extensions={"sni_hostname": target.raw_host.decode()},
        ) as r:
            r.raise_for_status()
            if r.headers.get("content-encoding", "identity") != "identity":
                raise ValueError()
            for block in r.iter_raw(32768):
                if (
                    monotonic() - start > 20
                    or len(data) + len(block) > get_settings().max_upload_mb * 1024**2
                ):
                    raise ValueError()
                data.extend(block)
    return trafilatura.extract(bytes(data)) or ""
