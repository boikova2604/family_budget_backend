"""Real client IP when behind Traefik or other reverse proxy."""

from starlette.requests import Request


def get_client_ip(request: Request) -> str:
    """Return the real client IP, using X-Forwarded-For or X-Real-IP when behind a proxy."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        # First IP is the client when proxy appends: "client, proxy1, proxy2"
        return forwarded.split(",")[0].strip()
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip.strip()
    if request.client:
        return request.client.host
    return "unknown"
