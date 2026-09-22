from urllib.parse import urljoin


def resolve_url(base_url: str, path: str) -> str:
    """
    Purpose:
        Resolve a request path against a base URL.
    Ingress:
        : Base service URL
        : Relative request path or absolute URL
    Egress:
        : Resolved request URL.
    """

    base_url = base_url.rstrip("/") + "/"

    if path.startswith(("http://", "https://")):
        return path

    return urljoin(base_url, path.lstrip("/"))