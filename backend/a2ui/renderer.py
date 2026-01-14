"""
A2UI Renderer - Generates A2UI messages for the restaurant application
Creates surfaces with components for menu, orders, and status tracking
"""
from typing import AsyncIterator
import json
from .messages import (
    SurfaceUpdate,
    DataModelUpdate,
    BeginRendering,
)
from .components import (
    TextComponent,
    ButtonComponent,
    ImageComponent,
    CardComponent,
    ColumnComponent,
    RowComponent,
    ProgressComponent,
    BadgeComponent,
)


class A2UIRenderer:
    """
    Generates A2UI messages for the restaurant application.
    Uses streaming JSONL format for progressive rendering.
    """

    @staticmethod
    async def render_menu_item(
        surface_id: str,
        item_id: str,
        name: str,
        description: str,
        price: float,
        image_url: str,
        category: str,
    ) -> AsyncIterator[str]:
        """Render a menu item card"""
        # Create components
        image = ImageComponent(
            id=f"img_{item_id}",
            src=image_url,
            alt=name,
            width=200,
            height=150,
        )

        title = TextComponent(
            id=f"title_{item_id}",
            text=name,
            style="heading",
        )

        desc = TextComponent(
            id=f"desc_{item_id}",
            text=description,
            style="body",
        )

        price_text = TextComponent(
            id=f"price_{item_id}",
            text=f"₹{price:.2f}",
            style="price",
            color="#e65100",
        )

        category_badge = BadgeComponent(
            id=f"cat_{item_id}",
            text=category,
            variant="default",
        )

        order_btn = ButtonComponent(
            id=f"order_{item_id}",
            label="Order Now",
            action=f"order_item:{item_id}",
            variant="primary",
        )

        info_col = ColumnComponent(
            id=f"info_{item_id}",
            children=[
                title.id,
                desc.id,
                category_badge.id,
                price_text.id,
            ],
            gap=4,
        )

        row = RowComponent(
            id=f"row_{item_id}",
            children=[image.id, info_col.id],
            gap=16,
            align="start",
        )

        card = CardComponent(
            id=f"card_{item_id}",
            children=[row.id, order_btn.id],
            padding=16,
        )

        # Create surface update with all components
        surface = SurfaceUpdate(
            surface_id=surface_id,
            components=[
                image.to_dict(),
                title.to_dict(),
                desc.to_dict(),
                price_text.to_dict(),
                category_badge.to_dict(),
                order_btn.to_dict(),
                info_col.to_dict(),
                row.to_dict(),
                card.to_dict(),
            ]
        )

        yield surface.to_jsonl() + "\n"

        # Begin rendering
        begin = BeginRendering(
            surface_id=surface_id,
            root_component_id=card.id,
        )
        yield begin.to_jsonl() + "\n"

    @staticmethod
    async def render_order_status(
        surface_id: str,
        order_id: str,
        status: str,
        progress: int,
        item_name: str,
        estimated_time: str,
        steps: list[dict],
    ) -> AsyncIterator[str]:
        """Render order status tracking UI"""
        # Create progress steps
        step_components = []
        step_ids = []

        for i, step in enumerate(steps):
            status_variant = "success" if step["completed"] else (
                "warning" if step["current"] else "default"
            )

            step_badge = BadgeComponent(
                id=f"step_badge_{order_id}_{i}",
                text=step["name"],
                variant=status_variant,
            )

            step_text = TextComponent(
                id=f"step_text_{order_id}_{i}",
                text=step.get("time", ""),
                style="caption",
            )

            step_col = ColumnComponent(
                id=f"step_col_{order_id}_{i}",
                children=[step_badge.id, step_text.id],
                gap=2,
                align="center",
            )

            step_components.extend([step_badge, step_text, step_col])
            step_ids.append(step_col.id)

        # Main components
        title = TextComponent(
            id=f"order_title_{order_id}",
            text=f"Order #{order_id[:8]}",
            style="heading",
        )

        item_text = TextComponent(
            id=f"order_item_{order_id}",
            text=item_name,
            style="body",
        )

        status_badge = BadgeComponent(
            id=f"order_status_{order_id}",
            text=status,
            variant="warning" if status != "Delivered" else "success",
        )

        progress_bar = ProgressComponent(
            id=f"order_progress_{order_id}",
            value=progress,
            label=f"{progress}% Complete",
            status=status.lower(),
        )

        time_text = TextComponent(
            id=f"order_time_{order_id}",
            text=f"Estimated: {estimated_time}",
            style="caption",
        )

        steps_row = RowComponent(
            id=f"steps_row_{order_id}",
            children=step_ids,
            gap=16,
            justify="between",
        )

        content_col = ColumnComponent(
            id=f"content_col_{order_id}",
            children=[
                title.id,
                item_text.id,
                status_badge.id,
                progress_bar.id,
                time_text.id,
                steps_row.id,
            ],
            gap=12,
        )

        card = CardComponent(
            id=f"status_card_{order_id}",
            children=[content_col.id],
            padding=20,
        )

        # Collect all components
        all_components = [
            title.to_dict(),
            item_text.to_dict(),
            status_badge.to_dict(),
            progress_bar.to_dict(),
            time_text.to_dict(),
        ]

        for comp in step_components:
            all_components.append(comp.to_dict())

        all_components.extend([
            steps_row.to_dict(),
            content_col.to_dict(),
            card.to_dict(),
        ])

        # Create surface update
        surface = SurfaceUpdate(
            surface_id=surface_id,
            components=all_components,
        )

        yield surface.to_jsonl() + "\n"

        # Begin rendering
        begin = BeginRendering(
            surface_id=surface_id,
            root_component_id=card.id,
        )
        yield begin.to_jsonl() + "\n"

    @staticmethod
    async def render_chat_message(
        surface_id: str,
        message_id: str,
        role: str,
        content: str,
    ) -> AsyncIterator[str]:
        """Render a chat message"""
        text = TextComponent(
            id=f"msg_text_{message_id}",
            text=content,
            style="body",
        )

        role_badge = BadgeComponent(
            id=f"msg_role_{message_id}",
            text=role.capitalize(),
            variant="default" if role == "user" else "success",
        )

        col = ColumnComponent(
            id=f"msg_col_{message_id}",
            children=[role_badge.id, text.id],
            gap=4,
        )

        card = CardComponent(
            id=f"msg_card_{message_id}",
            children=[col.id],
            padding=12,
        )

        surface = SurfaceUpdate(
            surface_id=surface_id,
            components=[
                text.to_dict(),
                role_badge.to_dict(),
                col.to_dict(),
                card.to_dict(),
            ],
        )

        yield surface.to_jsonl() + "\n"

        begin = BeginRendering(
            surface_id=surface_id,
            root_component_id=card.id,
        )
        yield begin.to_jsonl() + "\n"

    @staticmethod
    async def render_menu_list(
        surface_id: str,
        items: list[dict],
    ) -> AsyncIterator[str]:
        """Render full menu list"""
        all_components = []
        card_ids = []

        for item in items:
            item_id = item["id"]

            image = ImageComponent(
                id=f"img_{item_id}",
                src=item["image_url"],
                alt=item["name"],
                width=150,
                height=100,
            )

            title = TextComponent(
                id=f"title_{item_id}",
                text=item["name"],
                style="heading",
            )

            desc = TextComponent(
                id=f"desc_{item_id}",
                text=item["description"][:100] + "..." if len(item["description"]) > 100 else item["description"],
                style="body",
            )

            price_text = TextComponent(
                id=f"price_{item_id}",
                text=f"₹{item['price']:.2f}",
                style="price",
                color="#e65100",
            )

            order_btn = ButtonComponent(
                id=f"order_{item_id}",
                label="Add to Order",
                action=f"order_item:{item_id}",
                variant="primary",
            )

            info_col = ColumnComponent(
                id=f"info_{item_id}",
                children=[title.id, desc.id, price_text.id, order_btn.id],
                gap=8,
            )

            row = RowComponent(
                id=f"row_{item_id}",
                children=[image.id, info_col.id],
                gap=16,
            )

            card = CardComponent(
                id=f"card_{item_id}",
                children=[row.id],
                padding=12,
            )

            all_components.extend([
                image.to_dict(),
                title.to_dict(),
                desc.to_dict(),
                price_text.to_dict(),
                order_btn.to_dict(),
                info_col.to_dict(),
                row.to_dict(),
                card.to_dict(),
            ])
            card_ids.append(card.id)

        # Root column containing all cards
        menu_col = ColumnComponent(
            id="menu_column",
            children=card_ids,
            gap=16,
        )
        all_components.append(menu_col.to_dict())

        surface = SurfaceUpdate(
            surface_id=surface_id,
            components=all_components,
        )

        yield surface.to_jsonl() + "\n"

        begin = BeginRendering(
            surface_id=surface_id,
            root_component_id=menu_col.id,
        )
        yield begin.to_jsonl() + "\n"
