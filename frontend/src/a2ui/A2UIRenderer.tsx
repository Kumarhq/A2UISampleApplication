/**
 * A2UI Renderer
 * Renders A2UI components based on the Google A2UI protocol
 */
import React from 'react';
import { A2UIComponent, Surface, BoundValue } from '../types/a2ui';

interface A2UIRendererProps {
  surface: Surface;
  onAction: (action: string, componentId: string, data?: any) => void;
}

// Resolve bound value from data model
function resolveBoundValue(value: any, dataModel: Record<string, any>): any {
  if (!value) return value;

  if (typeof value === 'object' && 'path' in value) {
    const path = value.path as string;
    const keys = path.replace(/^\//, '').split('/');
    let result = dataModel;
    for (const key of keys) {
      result = result?.[key];
    }
    return result;
  }

  if (typeof value === 'object' && 'value' in value) {
    return value.value;
  }

  return value;
}

// Individual component renderers
const TextRenderer: React.FC<{
  component: A2UIComponent;
  dataModel: Record<string, any>;
}> = ({ component, dataModel }) => {
  const text = resolveBoundValue(component.text, dataModel);
  const style = component.style || 'body';

  const styleClasses: Record<string, string> = {
    heading: 'text-xl font-bold text-gray-900',
    body: 'text-base text-gray-700',
    caption: 'text-sm text-gray-500',
    price: 'text-lg font-bold',
  };

  return (
    <span
      className={styleClasses[style]}
      style={{ color: component.color }}
    >
      {text}
    </span>
  );
};

const ButtonRenderer: React.FC<{
  component: A2UIComponent;
  dataModel: Record<string, any>;
  onAction: (action: string, componentId: string) => void;
}> = ({ component, dataModel, onAction }) => {
  const label = resolveBoundValue(component.label, dataModel);
  const variant = component.variant || 'primary';

  const variantClasses: Record<string, string> = {
    primary: 'bg-orange-600 text-white hover:bg-orange-700',
    secondary: 'bg-gray-200 text-gray-800 hover:bg-gray-300',
    danger: 'bg-red-600 text-white hover:bg-red-700',
  };

  return (
    <button
      className={`px-4 py-2 rounded-md transition-colors font-medium ${variantClasses[variant]} ${
        component.disabled ? 'opacity-50 cursor-not-allowed' : ''
      }`}
      disabled={component.disabled}
      onClick={() => onAction(component.action, component.id)}
    >
      {label}
    </button>
  );
};

const ImageRenderer: React.FC<{
  component: A2UIComponent;
  dataModel: Record<string, any>;
}> = ({ component, dataModel }) => {
  const src = resolveBoundValue(component.src, dataModel);

  return (
    <img
      src={src}
      alt={component.alt || ''}
      width={component.width}
      height={component.height}
      className="rounded-lg object-cover"
      onError={(e) => {
        (e.target as HTMLImageElement).src = 'https://placehold.co/400x300/e65100/ffffff?text=Image';
      }}
    />
  );
};

const ProgressRenderer: React.FC<{
  component: A2UIComponent;
  dataModel: Record<string, any>;
}> = ({ component, dataModel }) => {
  const value = resolveBoundValue(component.value, dataModel) || 0;
  const label = resolveBoundValue(component.label, dataModel);

  return (
    <div className="w-full">
      {label && <span className="text-sm text-gray-600 mb-1 block">{label}</span>}
      <div className="progress-bar">
        <div
          className="progress-fill"
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  );
};

const BadgeRenderer: React.FC<{
  component: A2UIComponent;
  dataModel: Record<string, any>;
}> = ({ component, dataModel }) => {
  const text = resolveBoundValue(component.text, dataModel);
  const variant = component.variant || 'default';

  const variantClasses: Record<string, string> = {
    default: 'a2ui-badge-default',
    success: 'a2ui-badge-success',
    warning: 'a2ui-badge-warning',
    error: 'a2ui-badge-error',
  };

  return (
    <span className={`a2ui-badge ${variantClasses[variant]}`}>
      {text}
    </span>
  );
};

// Recursive component renderer
const ComponentRenderer: React.FC<{
  componentId: string;
  surface: Surface;
  onAction: (action: string, componentId: string) => void;
}> = ({ componentId, surface, onAction }) => {
  const component = surface.components.get(componentId);

  if (!component) {
    return null;
  }

  const { dataModel } = surface;

  // Render children for container components
  const renderChildren = (childIds: string[]) => {
    return childIds.map((childId) => (
      <ComponentRenderer
        key={childId}
        componentId={childId}
        surface={surface}
        onAction={onAction}
      />
    ));
  };

  switch (component.type) {
    case 'Text':
      return <TextRenderer component={component} dataModel={dataModel} />;

    case 'Button':
      return (
        <ButtonRenderer
          component={component}
          dataModel={dataModel}
          onAction={onAction}
        />
      );

    case 'Image':
      return <ImageRenderer component={component} dataModel={dataModel} />;

    case 'Progress':
      return <ProgressRenderer component={component} dataModel={dataModel} />;

    case 'Badge':
      return <BadgeRenderer component={component} dataModel={dataModel} />;

    case 'Card':
      return (
        <div
          className="a2ui-card"
          style={{ padding: component.padding || 16 }}
        >
          {component.title && (
            <h3 className="text-lg font-bold mb-2">{component.title}</h3>
          )}
          <div className="flex flex-col gap-2">
            {renderChildren(component.children || [])}
          </div>
        </div>
      );

    case 'Column':
      return (
        <div
          className="flex flex-col"
          style={{
            gap: component.gap || 8,
            alignItems: component.align === 'center' ? 'center' :
                       component.align === 'end' ? 'flex-end' : 'flex-start',
          }}
        >
          {renderChildren(component.children || [])}
        </div>
      );

    case 'Row':
      return (
        <div
          className="flex flex-row flex-wrap"
          style={{
            gap: component.gap || 8,
            alignItems: component.align === 'center' ? 'center' :
                       component.align === 'end' ? 'flex-end' : 'flex-start',
            justifyContent: component.justify === 'center' ? 'center' :
                           component.justify === 'end' ? 'flex-end' :
                           component.justify === 'between' ? 'space-between' : 'flex-start',
          }}
        >
          {renderChildren(component.children || [])}
        </div>
      );

    case 'List':
      return (
        <div className="flex flex-col gap-2">
          {renderChildren(component.children || [])}
        </div>
      );

    case 'Divider':
      return <hr className="border-gray-200 my-2" />;

    default:
      console.warn(`Unknown component type: ${component.type}`);
      return null;
  }
};

// Main A2UI Renderer
export const A2UIRenderer: React.FC<A2UIRendererProps> = ({
  surface,
  onAction,
}) => {
  if (!surface.rootComponentId) {
    return null;
  }

  return (
    <ComponentRenderer
      componentId={surface.rootComponentId}
      surface={surface}
      onAction={onAction}
    />
  );
};

export default A2UIRenderer;
