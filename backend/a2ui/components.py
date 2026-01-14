"""
A2UI Component Definitions
Standard catalog components for the restaurant application

Uses adjacency list model:
- Components stored as flat list
- Tree structure via ID references
- Data binding via BoundValue
"""
from typing import Any, Optional, Union
from pydantic import BaseModel, Field
import uuid


class BoundValue(BaseModel):
    """
    Data binding value - can be literal or path reference.

    Examples:
        - Literal: {"value": "Hello World"}
        - Path: {"path": "/user/name"}
    """
    value: Optional[Any] = None
    path: Optional[str] = None

    @classmethod
    def literal(cls, value: Any) -> "BoundValue":
        """Create a literal bound value"""
        return cls(value=value)

    @classmethod
    def from_path(cls, path: str) -> "BoundValue":
        """Create a path-bound value"""
        return cls(path=path)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        if self.path:
            return {"path": self.path}
        return {"value": self.value}


class A2UIComponent(BaseModel):
    """Base class for A2UI components"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str

    def to_dict(self) -> dict:
        """Convert to dictionary for A2UI message"""
        data = self.model_dump(exclude_none=True)
        # Convert BoundValue objects
        for key, val in data.items():
            if isinstance(val, dict) and ("value" in val or "path" in val):
                continue  # Already in correct format
        return data


class TextComponent(A2UIComponent):
    """Text display component"""
    type: str = "Text"
    text: Union[str, dict]  # Can be literal or BoundValue
    style: Optional[str] = None  # "heading", "body", "caption", "price"
    color: Optional[str] = None

    def __init__(self, text: Union[str, BoundValue], **kwargs):
        if isinstance(text, BoundValue):
            super().__init__(text=text.to_dict(), **kwargs)
        else:
            super().__init__(text=text, **kwargs)


class ButtonComponent(A2UIComponent):
    """Interactive button component"""
    type: str = "Button"
    label: Union[str, dict]
    action: str  # Action identifier for userAction
    variant: Optional[str] = "primary"  # "primary", "secondary", "danger"
    disabled: Optional[bool] = False

    def __init__(self, label: Union[str, BoundValue], action: str, **kwargs):
        if isinstance(label, BoundValue):
            super().__init__(label=label.to_dict(), action=action, **kwargs)
        else:
            super().__init__(label=label, action=action, **kwargs)


class ImageComponent(A2UIComponent):
    """Image display component"""
    type: str = "Image"
    src: Union[str, dict]  # URL or BoundValue
    alt: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None

    def __init__(self, src: Union[str, BoundValue], **kwargs):
        if isinstance(src, BoundValue):
            super().__init__(src=src.to_dict(), **kwargs)
        else:
            super().__init__(src=src, **kwargs)


class CardComponent(A2UIComponent):
    """Container card component"""
    type: str = "Card"
    children: list[str] = Field(default_factory=list)  # Child component IDs
    title: Optional[str] = None
    padding: Optional[int] = 16


class ListComponent(A2UIComponent):
    """List container with template support"""
    type: str = "List"
    items_path: Optional[str] = None  # Path to data array
    template_id: Optional[str] = None  # Component ID to use as template
    children: list[str] = Field(default_factory=list)  # Static children


class ColumnComponent(A2UIComponent):
    """Vertical layout container"""
    type: str = "Column"
    children: list[str] = Field(default_factory=list)
    gap: Optional[int] = 8
    align: Optional[str] = "start"  # "start", "center", "end"


class RowComponent(A2UIComponent):
    """Horizontal layout container"""
    type: str = "Row"
    children: list[str] = Field(default_factory=list)
    gap: Optional[int] = 8
    align: Optional[str] = "center"
    justify: Optional[str] = "start"  # "start", "center", "end", "between"


class ProgressComponent(A2UIComponent):
    """Progress indicator component"""
    type: str = "Progress"
    value: Union[int, dict] = 0  # 0-100 or BoundValue
    label: Optional[Union[str, dict]] = None
    status: Optional[str] = None  # "pending", "in_progress", "completed"

    def __init__(
        self,
        value: Union[int, BoundValue] = 0,
        label: Union[str, BoundValue, None] = None,
        **kwargs
    ):
        val = value.to_dict() if isinstance(value, BoundValue) else value
        lbl = label.to_dict() if isinstance(label, BoundValue) else label
        super().__init__(value=val, label=lbl, **kwargs)


class InputComponent(A2UIComponent):
    """Text input component"""
    type: str = "Input"
    placeholder: Optional[str] = None
    value: Optional[Union[str, dict]] = None
    action: str = "input_change"  # Action on change


class DividerComponent(A2UIComponent):
    """Visual divider"""
    type: str = "Divider"


class BadgeComponent(A2UIComponent):
    """Status badge component"""
    type: str = "Badge"
    text: Union[str, dict]
    variant: Optional[str] = "default"  # "default", "success", "warning", "error"

    def __init__(self, text: Union[str, BoundValue], **kwargs):
        if isinstance(text, BoundValue):
            super().__init__(text=text.to_dict(), **kwargs)
        else:
            super().__init__(text=text, **kwargs)
