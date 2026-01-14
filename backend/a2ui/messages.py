"""
A2UI Protocol Message Types
Implements Google's A2UI v0.8 specification

Server-to-Client Messages:
- surfaceUpdate: Delivers component definitions
- dataModelUpdate: Provides dynamic data for UI
- beginRendering: Signals readiness to render
- deleteSurface: Removes a UI region

Client-to-Server Messages:
- userAction: Reports user interactions
"""
from typing import Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class A2UIMessage(BaseModel):
    """Base class for A2UI messages"""
    type: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    def to_jsonl(self) -> str:
        """Convert to JSONL format for streaming"""
        return self.model_dump_json()


class SurfaceUpdate(A2UIMessage):
    """
    Delivers component definitions as a flat list.
    Components use adjacency list model with ID references.
    """
    type: str = "surfaceUpdate"
    surface_id: str
    components: list[dict] = Field(default_factory=list)

    def add_component(self, component: dict):
        """Add a component to the surface"""
        self.components.append(component)


class DataModelUpdate(A2UIMessage):
    """
    Provides dynamic data for UI population.
    Uses JSON Pointer paths for data binding.
    """
    type: str = "dataModelUpdate"
    surface_id: str
    data: dict = Field(default_factory=dict)
    path: Optional[str] = None  # JSON Pointer path for partial updates

    def set_data(self, path: str, value: Any):
        """Set data at a specific path"""
        keys = path.strip("/").split("/")
        current = self.data
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[keys[-1]] = value


class BeginRendering(A2UIMessage):
    """
    Signals readiness to render, specifying root component.
    Triggers the client to start rendering from buffered components.
    """
    type: str = "beginRendering"
    surface_id: str
    root_component_id: str
    catalog_id: str = "standard"


class DeleteSurface(A2UIMessage):
    """
    Removes a UI region.
    Used when a surface is no longer needed.
    """
    type: str = "deleteSurface"
    surface_id: str


class UserAction(BaseModel):
    """
    Client-to-Server message for user interactions.
    Reports button clicks, form submissions, etc.
    """
    type: str = "userAction"
    surface_id: str
    component_id: str
    action: str  # "click", "submit", "change", etc.
    data: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
