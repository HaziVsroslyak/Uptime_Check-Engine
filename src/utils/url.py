from dataclasses import dataclass

@dataclass()
class TargetURL:
    scheme: str
    host: str
    port: int | None
    path: str | None


def parse_url(url: str) -> TargetURL:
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
    else:
        host = host_port
        if scheme == "http":
            port = 80
        elif scheme == "https":
            port = 443
        else:
            port = None
    return TargetURL(
        scheme=scheme, host=host, port=port, path=path
    )