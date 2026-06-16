"""RIG App Studio — agent package."""
from .component_emitter import emit as component_emit
from .deploy_advisor import advise as deploy_advise
from .readme_writer import write as readme_write
from .route_builder import build as route_build
from .scaffold_generator import create as scaffold_create
from .spec_parser import (
    AISlotSpec,
    AppSpec,
    Archetype,
    AuthSpec,
    BackendSpec,
    EndpointKind,
    EndpointSpec,
    FieldSpec,
    FieldType,
    IntegrationKind,
    IntegrationSpec,
    ModelSpec,
    Owner,
    PageSpec,
    RuntimeAISpec,
    SchemaSpec,
    SlotContract,
    SpecMeta,
    StackManifest,
    from_v1_dict,
    parse,
)

__all__ = [
    "parse", "from_v1_dict", "AppSpec", "PageSpec",
    "Archetype", "Owner", "FieldType", "EndpointKind",
    "FieldSpec", "ModelSpec", "SchemaSpec", "EndpointSpec", "AuthSpec", "BackendSpec",
    "IntegrationKind", "IntegrationSpec",
    "RuntimeAISpec", "SlotContract", "AISlotSpec",
    "StackManifest", "SpecMeta",
    "scaffold_create",
    "route_build",
    "component_emit",
    "readme_write",
    "deploy_advise",
]
