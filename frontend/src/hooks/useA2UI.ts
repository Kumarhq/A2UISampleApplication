/**
 * useA2UI Hook
 * Manages A2UI streaming and surface state
 */
import { useState, useCallback, useRef } from 'react';
import {
  Surface,
  A2UIComponent,
  SurfaceUpdate,
  DataModelUpdate,
  BeginRendering,
} from '../types/a2ui';

interface UseA2UIOptions {
  onAction?: (action: string, componentId: string, data?: any) => void;
}

export function useA2UI(options: UseA2UIOptions = {}) {
  const [surfaces, setSurfaces] = useState<Map<string, Surface>>(new Map());
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  // Process A2UI message
  const processMessage = useCallback((message: any) => {
    switch (message.type) {
      case 'surfaceUpdate': {
        const update = message as SurfaceUpdate;
        setSurfaces((prev) => {
          const newSurfaces = new Map(prev);
          let surface = newSurfaces.get(update.surface_id);

          if (!surface) {
            surface = {
              id: update.surface_id,
              components: new Map(),
              dataModel: {},
            };
          }

          // Add/update components
          for (const component of update.components) {
            surface.components.set(component.id, component);
          }

          newSurfaces.set(update.surface_id, surface);
          return newSurfaces;
        });
        break;
      }

      case 'dataModelUpdate': {
        const update = message as DataModelUpdate;
        setSurfaces((prev) => {
          const newSurfaces = new Map(prev);
          const surface = newSurfaces.get(update.surface_id);

          if (surface) {
            if (update.path) {
              // Partial update at path
              const keys = update.path.replace(/^\//, '').split('/');
              let current = surface.dataModel;
              for (let i = 0; i < keys.length - 1; i++) {
                if (!current[keys[i]]) {
                  current[keys[i]] = {};
                }
                current = current[keys[i]];
              }
              current[keys[keys.length - 1]] = update.data;
            } else {
              // Full update
              surface.dataModel = { ...surface.dataModel, ...update.data };
            }
            newSurfaces.set(update.surface_id, { ...surface });
          }

          return newSurfaces;
        });
        break;
      }

      case 'beginRendering': {
        const begin = message as BeginRendering;
        setSurfaces((prev) => {
          const newSurfaces = new Map(prev);
          const surface = newSurfaces.get(begin.surface_id);

          if (surface) {
            surface.rootComponentId = begin.root_component_id;
            newSurfaces.set(begin.surface_id, { ...surface });
          }

          return newSurfaces;
        });
        break;
      }

      case 'deleteSurface': {
        setSurfaces((prev) => {
          const newSurfaces = new Map(prev);
          newSurfaces.delete(message.surface_id);
          return newSurfaces;
        });
        break;
      }
    }
  }, []);

  // Stream A2UI from endpoint
  const streamA2UI = useCallback(async (url: string) => {
    // Cancel any existing stream
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    abortControllerRef.current = new AbortController();
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(url, {
        signal: abortControllerRef.current.signal,
      });

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('No response body');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();

        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        // Process complete lines (JSONL format)
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.trim()) {
            try {
              const message = JSON.parse(line);
              processMessage(message);
            } catch (e) {
              console.warn('Failed to parse A2UI message:', line);
            }
          }
        }
      }

      // Process any remaining buffer
      if (buffer.trim()) {
        try {
          const message = JSON.parse(buffer);
          processMessage(message);
        } catch (e) {
          console.warn('Failed to parse final A2UI message:', buffer);
        }
      }
    } catch (err) {
      if ((err as Error).name !== 'AbortError') {
        setError((err as Error).message);
        console.error('A2UI stream error:', err);
      }
    } finally {
      setIsLoading(false);
    }
  }, [processMessage]);

  // Send chat message
  const sendMessage = useCallback(async (
    message: string,
    sessionId?: string,
    orderId?: string
  ) => {
    const params = new URLSearchParams({ message });
    if (sessionId) params.append('session_id', sessionId);
    if (orderId) params.append('order_id', orderId);

    await streamA2UI(`/api/chat/stream?${params.toString()}`);
  }, [streamA2UI]);

  // Load menu
  const loadMenu = useCallback(async (category?: string) => {
    const params = category ? `?category=${category}` : '';
    await streamA2UI(`/api/menu/stream${params}`);
  }, [streamA2UI]);

  // Load order status
  const loadOrderStatus = useCallback(async (orderId: string) => {
    await streamA2UI(`/api/orders/${orderId}/status/stream`);
  }, [streamA2UI]);

  // Handle user action
  const handleAction = useCallback(async (
    action: string,
    componentId: string,
    surfaceId?: string
  ) => {
    // Call external handler if provided
    if (options.onAction) {
      options.onAction(action, componentId);
    }

    // Handle order_item action
    if (action.startsWith('order_item:')) {
      const itemId = action.split(':')[1];
      // Fetch item name and send order message
      try {
        const response = await fetch(`/api/menu/${itemId}`);
        const item = await response.json();
        await sendMessage(`I want to order ${item.name}`);
      } catch (err) {
        console.error('Failed to process order action:', err);
      }
    }
  }, [options.onAction, sendMessage]);

  // Clear all surfaces
  const clearSurfaces = useCallback(() => {
    setSurfaces(new Map());
  }, []);

  // Cancel ongoing stream
  const cancelStream = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
  }, []);

  return {
    surfaces,
    isLoading,
    error,
    sendMessage,
    loadMenu,
    loadOrderStatus,
    handleAction,
    clearSurfaces,
    cancelStream,
    streamA2UI,
  };
}

export default useA2UI;
