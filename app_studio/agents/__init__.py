"""RIG App Studio — agent package."""
from .spec_parser import (
    parse,
    from_v1_dict,
    AppSpec,
    PageSpec,
    Archetype,
    Owner,
    FieldType,
    EndpointKind,
    FieldSpec,
    ModelSpec,
    SchemaSpec,
    EndpointSpec,
    AuthSpec,
    BackendSpec,
    IntegrationKind,
    IntegrationSpec,
    RuntimeAISpec,
    SlotContract,
    AISlotSpec,
    StackManifest,
    SpecMeta,
)
from .scaffold_generator import create as scaffold_create
from .route_builder import build as route_build
from .component_emitter import emit as component_emit
from .readme_writer import write as readme_write
from .deploy_advisor import advise as deploy_advise
from .ai_executor import (
    execute_slot,
    execute_slots_parallel,
    execute_slots_with_report,
    SlotExecutionError,
    SlotExecutionReport,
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
    "execute_slot",
    "execute_slots_parallel",
    "execute_slots_with_report",
    "SlotExecutionError",
    "SlotExecutionReport",
]
