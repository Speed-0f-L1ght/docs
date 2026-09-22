from .start import start_router
from .common import common_router


def get_routers():
    """Return all VK bot routers."""
    return [
        start_router,
        common_router,
    ]
