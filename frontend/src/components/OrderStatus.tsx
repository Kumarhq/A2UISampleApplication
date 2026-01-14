/**
 * Order Status Component
 * Displays real-time order tracking
 */
import React from 'react';
import { CheckCircle, Clock, Truck, ChefHat, Package } from 'lucide-react';

interface OrderStep {
  name: string;
  completed: boolean;
  current: boolean;
  time?: string;
}

interface OrderStatusProps {
  orderId: string;
  itemName: string;
  status: string;
  progress: number;
  estimatedTime?: string;
  steps: OrderStep[];
  onSimulate?: () => void;
}

export const OrderStatus: React.FC<OrderStatusProps> = ({
  orderId,
  itemName,
  status,
  progress,
  estimatedTime,
  steps,
  onSimulate,
}) => {
  const getStepIcon = (stepName: string, completed: boolean, current: boolean) => {
    const iconClass = completed
      ? 'text-green-600'
      : current
      ? 'text-orange-600 animate-pulse'
      : 'text-gray-400';

    const icons: Record<string, React.ReactNode> = {
      'Order Placed': <Package className={`w-5 h-5 ${iconClass}`} />,
      'Confirmed': <CheckCircle className={`w-5 h-5 ${iconClass}`} />,
      'Preparing': <ChefHat className={`w-5 h-5 ${iconClass}`} />,
      'Ready': <Clock className={`w-5 h-5 ${iconClass}`} />,
      'Delivered': <Truck className={`w-5 h-5 ${iconClass}`} />,
    };

    return icons[stepName] || <CheckCircle className={`w-5 h-5 ${iconClass}`} />;
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-bold text-gray-900">
            Order #{orderId.slice(0, 8)}
          </h3>
          <p className="text-gray-600">{itemName}</p>
        </div>
        <span
          className={`px-3 py-1 rounded-full text-sm font-medium ${
            status === 'Delivered'
              ? 'bg-green-100 text-green-800'
              : 'bg-orange-100 text-orange-800'
          }`}
        >
          {status}
        </span>
      </div>

      {/* Progress Bar */}
      <div className="mb-6">
        <div className="flex justify-between text-sm text-gray-600 mb-2">
          <span>Progress</span>
          <span>{progress}%</span>
        </div>
        <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-orange-500 to-orange-600 transition-all duration-500 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Estimated Time */}
      {estimatedTime && status !== 'Delivered' && (
        <div className="mb-6 text-center">
          <span className="text-gray-500 text-sm">Estimated Ready:</span>
          <span className="ml-2 text-lg font-semibold text-orange-600">
            {estimatedTime}
          </span>
        </div>
      )}

      {/* Steps */}
      <div className="relative">
        {/* Progress Line */}
        <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-gray-200" />

        <div className="space-y-6">
          {steps.map((step, idx) => (
            <div key={idx} className="relative flex items-center gap-4">
              {/* Icon */}
              <div
                className={`relative z-10 w-12 h-12 rounded-full flex items-center justify-center ${
                  step.completed
                    ? 'bg-green-100'
                    : step.current
                    ? 'bg-orange-100'
                    : 'bg-gray-100'
                }`}
              >
                {getStepIcon(step.name, step.completed, step.current)}
              </div>

              {/* Content */}
              <div className="flex-1">
                <p
                  className={`font-medium ${
                    step.completed
                      ? 'text-green-700'
                      : step.current
                      ? 'text-orange-700'
                      : 'text-gray-500'
                  }`}
                >
                  {step.name}
                </p>
                {step.time && (
                  <p className="text-sm text-gray-400">{step.time}</p>
                )}
              </div>

              {/* Status indicator */}
              {step.completed && (
                <CheckCircle className="w-5 h-5 text-green-600" />
              )}
              {step.current && !step.completed && (
                <div className="w-3 h-3 bg-orange-600 rounded-full animate-pulse" />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Simulate Button (for demo) */}
      {onSimulate && status !== 'Delivered' && (
        <div className="mt-6 pt-4 border-t border-gray-200">
          <button
            onClick={onSimulate}
            className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
          >
            Simulate Progress (Demo)
          </button>
        </div>
      )}
    </div>
  );
};

export default OrderStatus;
