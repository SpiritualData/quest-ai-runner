"""ALTERNATIVE: the hub's backend, measured on QAR's cases. One production backend (the hub's `SerperBackend`) behind WebResearchAdapter, served the case's
serper payload through the fixture HTTP seam. Zero model calls, zero network."""
from hubofhubs.api import backends as hub_backends  # noqa: F401  (the hub's backends, built by _vendor.backend_for)
from web_search.impls._vendor import single

build = single("serper")
