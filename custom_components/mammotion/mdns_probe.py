"""Directed legacy-unicast mDNS discovery across routed container networks."""
from __future__ import annotations

import asyncio
import logging
import socket

from zeroconf import DNSIncoming, DNSOutgoing, DNSQuestion
from zeroconf.const import _CLASS_IN, _FLAGS_QR_QUERY, _MDNS_PORT, _TYPE_PTR

SERVICE_TYPE = "_mammotion-ha._tcp.local."
_LOGGER = logging.getLogger(__name__)


def names_from_response(packet: bytes) -> list[str]:
    """Read service instance names even when the reply contains only PTR."""
    incoming = DNSIncoming(packet)
    if not incoming.valid or not incoming.is_response():
        return []
    names: list[str] = []
    suffix = "." + SERVICE_TYPE.rstrip(".")
    for record in incoming.answers():
        if record.type != _TYPE_PTR or record.name.casefold() != SERVICE_TYPE:
            continue
        alias = str(getattr(record, "alias", "")).rstrip(".")
        if alias.casefold().endswith(suffix):
            name = alias[:-len(suffix)].strip()
            if name and name not in names:
                names.append(name)
    return names


async def async_query_mower(host: str, *, timeout: float = 2.0) -> list[dict[str, str]]:
    """Request replies on an ephemeral port and pair PTR names with source IP.

    Unlike QU queries sent from 5353, legacy-unicast queries request a reply to
    the originating port. Firmware support is required; multicast remains a
    separate discovery path.
    """
    loop = asyncio.get_running_loop()
    query = DNSOutgoing(_FLAGS_QR_QUERY, multicast=False)
    query.add_question(DNSQuestion(SERVICE_TYPE, _TYPE_PTR, _CLASS_IN))
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setblocking(False)
            sock.bind(("0.0.0.0", 0))
            for packet in query.packets():
                await loop.sock_sendto(sock, packet, (host, _MDNS_PORT))
            async with asyncio.timeout(timeout):
                while True:
                    packet, sender = await loop.sock_recvfrom(sock, 65535)
                    if sender != (host, _MDNS_PORT):
                        continue
                    names = names_from_response(packet)
                    if names:
                        _LOGGER.debug("Mammotion directed PTR response from %s: %s", host, names)
                        return [{"device_name": name, "host": sender[0]} for name in names]
    except TimeoutError:
        _LOGGER.debug("No legacy-unicast Mammotion PTR response from %s", host)
    except OSError:
        _LOGGER.debug("Directed Mammotion PTR query failed for %s", host, exc_info=True)
    return []
