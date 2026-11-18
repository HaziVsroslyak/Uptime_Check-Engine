from dataclasses import dataclass

@dataclass()
class TargetURL:
    scheme: str
    host: str
    port: int | None
    path: str


def parse_url(url: str) -> TargetURL:
    if "://" not in url:
        raise ValueError("Link not like http/https://...")
    scheme, rest = url.split("://")
    if "/" in rest:
        host_port, path = rest.split("/", 1)
        path = "/" + path
    else:
        host_port = rest
        path = "/"
    if ":" in host_port:
        host, port = host_port.split(":")
        port = int(port)
        if not (1 <= port <= 65535):
            raise ValueError("Port number not in 0-65535")
    else:
        host = host_port
        if scheme not in ("http", "https"):
            raise ValueError("Error. Protocol not is HTTP or HTTPS. Another protocol doesn't support right now.")
        if scheme == "http":
            port = 80
        elif scheme == "https":
            port = 443
        else:
            port = None
    return TargetURL(
        scheme=scheme, host=host, port=port, path=path
    )