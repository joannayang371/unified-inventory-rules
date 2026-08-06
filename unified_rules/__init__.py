"""Canonical inventory business rules shared by meridian-oss and vantage-net.

The rule modules (``capacity``, ``lifecycle``, ``circuits``, ``dialects``) have
no web dependencies and can be imported directly; ``unified_rules.api`` wraps
them in the HTTP service.
"""

RULESET_VERSION = "1.0.0"
SOURCE_OF_TRUTH = "meridian-oss"
