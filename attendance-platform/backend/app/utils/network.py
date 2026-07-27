import ipaddress
from fastapi import Request

def parse_cidrs(raw: str):
    return [ipaddress.ip_network(item.strip(), strict=False) for item in raw.split(',') if item.strip()]

def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get('x-forwarded-for')
    if forwarded: return forwarded.split(',')[0].strip()
    return request.client.host if request.client else '0.0.0.0'

def ip_allowed(ip: str, cidrs: str) -> bool:
    address = ipaddress.ip_address(ip)
    return any(address in network for network in parse_cidrs(cidrs))
