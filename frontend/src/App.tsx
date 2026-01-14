/**
 * South Indian Restaurant - A2UI Application
 * Main application component
 */
import React, { useState, useEffect, useCallback } from 'react';
import { Menu, MessageSquare, ShoppingBag, RefreshCw } from 'lucide-react';
import { useA2UI } from './hooks/useA2UI';
import { A2UIRenderer } from './a2ui/A2UIRenderer';
import { ChatInterface } from './components/ChatInterface';
import { OrderStatus } from './components/OrderStatus';
import { MenuCard } from './components/MenuCard';
import { Surface } from './types/a2ui';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface Order {
  id: string;
  itemName: string;
  status: string;
  progress: number;
  estimatedTime?: string;
  steps: Array<{
    name: string;
    completed: boolean;
    current: boolean;
    time?: string;
  }>;
}

type Tab = 'chat' | 'menu' | 'orders';

function App() {
  const [activeTab, setActiveTab] = useState<Tab>('chat');
  const [messages, setMessages] = useState<Message[]>([]);
  const [menuItems, setMenuItems] = useState<any[]>([]);
  const [currentOrder, setCurrentOrder] = useState<Order | null>(null);
  const [sessionId] = useState(() => crypto.randomUUID());

  const {
    surfaces,
    isLoading,
    error,
    sendMessage,
    loadMenu,
    handleAction,
    clearSurfaces,
  } = useA2UI();

  // Load menu on mount
  useEffect(() => {
    fetchMenu();
  }, []);

  const fetchMenu = async () => {
    try {
      const response = await fetch('/api/menu/');
      const data = await response.json();
      setMenuItems(data.items || []);
    } catch (err) {
      console.error('Failed to fetch menu:', err);
    }
  };

  // Handle chat message
  const handleSendMessage = useCallback(async (content: string) => {
    // Add user message
    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // Send to backend
    await sendMessage(content, sessionId);

    // Process surfaces for messages
    surfaces.forEach((surface) => {
      if (surface.id === 'chat_surface' && surface.rootComponentId) {
        // Extract message from components
        const msgCard = surface.components.get(surface.rootComponentId);
        if (msgCard) {
          // Find text component
          surface.components.forEach((comp) => {
            if (comp.type === 'Text' && comp.style === 'body') {
              const assistantMessage: Message = {
                id: crypto.randomUUID(),
                role: 'assistant',
                content: typeof comp.text === 'string' ? comp.text : comp.text.value || '',
                timestamp: new Date(),
              };
              setMessages((prev) => [...prev, assistantMessage]);
            }
          });
        }
      }

      // Check for order creation
      if (surface.id.startsWith('order_') && surface.rootComponentId) {
        const orderId = surface.id.replace('order_', '');

        // Extract order data
        surface.components.forEach((comp) => {
          if (comp.type === 'Text' && comp.style === 'heading') {
            const itemName = typeof comp.text === 'string' ? comp.text : comp.text.value || '';

            setCurrentOrder({
              id: orderId,
              itemName,
              status: 'Confirmed',
              progress: 20,
              estimatedTime: '15 mins',
              steps: [
                { name: 'Order Placed', completed: true, current: false, time: new Date().toLocaleTimeString() },
                { name: 'Confirmed', completed: true, current: true },
                { name: 'Preparing', completed: false, current: false },
                { name: 'Ready', completed: false, current: false },
                { name: 'Delivered', completed: false, current: false },
              ],
            });

            // Add confirmation message
            const confirmMessage: Message = {
              id: crypto.randomUUID(),
              role: 'assistant',
              content: `Your order for ${itemName} has been confirmed! Track your order in the Orders tab.`,
              timestamp: new Date(),
            };
            setMessages((prev) => [...prev, confirmMessage]);

            setActiveTab('orders');
          }
        });
      }
    });
  }, [sendMessage, sessionId, surfaces]);

  // Handle menu item order
  const handleOrderItem = useCallback(async (itemId: string) => {
    const item = menuItems.find((i) => i.id === itemId);
    if (item) {
      await handleSendMessage(`I want to order ${item.name}`);
    }
  }, [menuItems, handleSendMessage]);

  // Simulate order progress
  const handleSimulateProgress = useCallback(async () => {
    if (!currentOrder) return;

    try {
      await fetch(`/api/orders/${currentOrder.id}/simulate`, {
        method: 'POST',
      });

      // Poll for updates
      const pollInterval = setInterval(async () => {
        try {
          const response = await fetch(`/api/orders/${currentOrder.id}`);
          const orderData = await response.json();

          setCurrentOrder((prev) => {
            if (!prev) return null;
            return {
              ...prev,
              status: orderData.status.replace(/_/g, ' ').replace(/\b\w/g, (c: string) => c.toUpperCase()),
              progress: orderData.progress,
              steps: orderData.menu_item ? [
                { name: 'Order Placed', completed: true, current: false, time: orderData.created_at?.slice(11, 16) },
                { name: 'Confirmed', completed: orderData.progress >= 20, current: orderData.progress === 20 },
                { name: 'Preparing', completed: orderData.progress >= 60, current: orderData.progress >= 40 && orderData.progress < 80 },
                { name: 'Ready', completed: orderData.progress >= 80, current: orderData.progress === 80 },
                { name: 'Delivered', completed: orderData.progress === 100, current: orderData.progress === 100 },
              ] : prev.steps,
            };
          });

          if (orderData.progress === 100) {
            clearInterval(pollInterval);

            // Add delivered message
            const deliveredMessage: Message = {
              id: crypto.randomUUID(),
              role: 'assistant',
              content: `Your ${currentOrder.itemName} has been delivered! Enjoy your meal!`,
              timestamp: new Date(),
            };
            setMessages((prev) => [...prev, deliveredMessage]);
          }
        } catch (err) {
          console.error('Poll error:', err);
        }
      }, 2000);

      // Cleanup after 30 seconds
      setTimeout(() => clearInterval(pollInterval), 30000);
    } catch (err) {
      console.error('Simulate error:', err);
    }
  }, [currentOrder]);

  // Handle A2UI action
  const onA2UIAction = useCallback((action: string, componentId: string) => {
    if (action.startsWith('order_item:')) {
      const itemId = action.split(':')[1];
      handleOrderItem(itemId);
    }
  }, [handleOrderItem]);

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-gradient-to-r from-orange-600 to-orange-700 text-white shadow-lg">
        <div className="max-w-6xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold">South Indian Restaurant</h1>
              <p className="text-orange-200 text-sm">
                Powered by A2UI Protocol & Kimi K2 LLM
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs bg-white/20 px-2 py-1 rounded">
                A2UI v0.8
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex gap-1">
            <button
              onClick={() => setActiveTab('chat')}
              className={`flex items-center gap-2 px-4 py-3 border-b-2 transition-colors ${
                activeTab === 'chat'
                  ? 'border-orange-600 text-orange-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              <MessageSquare className="w-5 h-5" />
              <span>Chat</span>
            </button>
            <button
              onClick={() => setActiveTab('menu')}
              className={`flex items-center gap-2 px-4 py-3 border-b-2 transition-colors ${
                activeTab === 'menu'
                  ? 'border-orange-600 text-orange-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              <Menu className="w-5 h-5" />
              <span>Menu</span>
            </button>
            <button
              onClick={() => setActiveTab('orders')}
              className={`flex items-center gap-2 px-4 py-3 border-b-2 transition-colors ${
                activeTab === 'orders'
                  ? 'border-orange-600 text-orange-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              <ShoppingBag className="w-5 h-5" />
              <span>Orders</span>
              {currentOrder && currentOrder.status !== 'Delivered' && (
                <span className="w-2 h-2 bg-orange-600 rounded-full animate-pulse" />
              )}
            </button>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-4 py-6">
        {/* Error Display */}
        {error && (
          <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            <p className="font-medium">Error</p>
            <p className="text-sm">{error}</p>
          </div>
        )}

        {/* Chat Tab */}
        {activeTab === 'chat' && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 h-[600px]">
              <ChatInterface
                messages={messages}
                isLoading={isLoading}
                onSendMessage={handleSendMessage}
              />
            </div>

            {/* A2UI Surfaces */}
            <div className="space-y-4">
              <h3 className="text-lg font-semibold text-gray-700">
                Dynamic UI (A2UI)
              </h3>
              {Array.from(surfaces.values())
                .filter((s) => s.rootComponentId && !s.id.includes('chat'))
                .map((surface) => (
                  <div key={surface.id} className="bg-white rounded-lg p-4 shadow">
                    <A2UIRenderer
                      surface={surface}
                      onAction={onA2UIAction}
                    />
                  </div>
                ))}
              {surfaces.size === 0 && (
                <p className="text-gray-500 text-sm">
                  A2UI components will appear here as you interact with the assistant.
                </p>
              )}
            </div>
          </div>
        )}

        {/* Menu Tab */}
        {activeTab === 'menu' && (
          <div>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Our Menu</h2>
              <button
                onClick={fetchMenu}
                className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
              >
                <RefreshCw className="w-4 h-4" />
                Refresh
              </button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {menuItems.map((item) => (
                <MenuCard
                  key={item.id}
                  item={item}
                  onOrder={handleOrderItem}
                />
              ))}
            </div>
          </div>
        )}

        {/* Orders Tab */}
        {activeTab === 'orders' && (
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Your Orders</h2>
            {currentOrder ? (
              <div className="max-w-lg mx-auto">
                <OrderStatus
                  orderId={currentOrder.id}
                  itemName={currentOrder.itemName}
                  status={currentOrder.status}
                  progress={currentOrder.progress}
                  estimatedTime={currentOrder.estimatedTime}
                  steps={currentOrder.steps}
                  onSimulate={currentOrder.status !== 'Delivered' ? handleSimulateProgress : undefined}
                />
              </div>
            ) : (
              <div className="text-center py-12">
                <ShoppingBag className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-500">No orders yet</p>
                <p className="text-sm text-gray-400 mt-2">
                  Start a conversation or browse the menu to place an order
                </p>
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-white py-6 mt-12">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <p className="text-gray-400 text-sm">
            Built with Google A2UI Protocol & Kimi K2 LLM
          </p>
          <p className="text-gray-500 text-xs mt-2">
            A demonstration of agent-driven interfaces for restaurant ordering
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
