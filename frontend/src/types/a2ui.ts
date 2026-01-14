/**
 * A2UI Protocol Types
 * Based on Google's A2UI v0.8 specification
 */

// Bound Value - can be literal or path reference
export interface BoundValue {
  value?: any;
  path?: string;
}

// Base component interface
export interface A2UIComponent {
  id: string;
  type: string;
  [key: string]: any;
}

// Text Component
export interface TextComponent extends A2UIComponent {
  type: 'Text';
  text: string | BoundValue;
  style?: 'heading' | 'body' | 'caption' | 'price';
  color?: string;
}

// Button Component
export interface ButtonComponent extends A2UIComponent {
  type: 'Button';
  label: string | BoundValue;
  action: string;
  variant?: 'primary' | 'secondary' | 'danger';
  disabled?: boolean;
}

// Image Component
export interface ImageComponent extends A2UIComponent {
  type: 'Image';
  src: string | BoundValue;
  alt?: string;
  width?: number;
  height?: number;
}

// Card Component
export interface CardComponent extends A2UIComponent {
  type: 'Card';
  children: string[];
  title?: string;
  padding?: number;
}

// List Component
export interface ListComponent extends A2UIComponent {
  type: 'List';
  children: string[];
  items_path?: string;
  template_id?: string;
}

// Column Component
export interface ColumnComponent extends A2UIComponent {
  type: 'Column';
  children: string[];
  gap?: number;
  align?: 'start' | 'center' | 'end';
}

// Row Component
export interface RowComponent extends A2UIComponent {
  type: 'Row';
  children: string[];
  gap?: number;
  align?: 'start' | 'center' | 'end';
  justify?: 'start' | 'center' | 'end' | 'between';
}

// Progress Component
export interface ProgressComponent extends A2UIComponent {
  type: 'Progress';
  value: number | BoundValue;
  label?: string | BoundValue;
  status?: string;
}

// Badge Component
export interface BadgeComponent extends A2UIComponent {
  type: 'Badge';
  text: string | BoundValue;
  variant?: 'default' | 'success' | 'warning' | 'error';
}

// Input Component
export interface InputComponent extends A2UIComponent {
  type: 'Input';
  placeholder?: string;
  value?: string | BoundValue;
  action: string;
}

// A2UI Message Types
export interface A2UIMessage {
  type: string;
  timestamp: string;
  message_id: string;
}

export interface SurfaceUpdate extends A2UIMessage {
  type: 'surfaceUpdate';
  surface_id: string;
  components: A2UIComponent[];
}

export interface DataModelUpdate extends A2UIMessage {
  type: 'dataModelUpdate';
  surface_id: string;
  data: Record<string, any>;
  path?: string;
}

export interface BeginRendering extends A2UIMessage {
  type: 'beginRendering';
  surface_id: string;
  root_component_id: string;
  catalog_id?: string;
}

export interface DeleteSurface extends A2UIMessage {
  type: 'deleteSurface';
  surface_id: string;
}

// User Action (client to server)
export interface UserAction {
  type: 'userAction';
  surface_id: string;
  component_id: string;
  action: string;
  data?: Record<string, any>;
}

// Surface state for rendering
export interface Surface {
  id: string;
  components: Map<string, A2UIComponent>;
  rootComponentId?: string;
  dataModel: Record<string, any>;
}
