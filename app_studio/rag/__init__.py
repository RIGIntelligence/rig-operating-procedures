"""app_studio.rag — Retrieval-Augmented Generation for App Studio.

Domain-grounded component generation without a live LLM or vector DB.
Uses a curated static corpus + keyword scoring to retrieve domain hints
that enrich archetype page and component generation.

Public API::
    from app_studio.rag import retrieve_domain_hints

Lane: D3-RIG-APP-STUDIO-V1
"""
from .retriever import retrieve_domain_hints, retrieve_top_k_hints

__all__ = ["retrieve_domain_hints", "retrieve_top_k_hints"]
