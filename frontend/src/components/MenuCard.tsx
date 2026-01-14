/**
 * Menu Card Component
 * Displays a single menu item
 */
import React from 'react';
import { Flame, Clock, Leaf } from 'lucide-react';

interface MenuItemData {
  id: string;
  name: string;
  description: string;
  price: number;
  category: string;
  image_url: string;
  is_vegetarian: boolean;
  spice_level: number;
  prep_time_minutes: number;
}

interface MenuCardProps {
  item: MenuItemData;
  onOrder: (itemId: string) => void;
}

export const MenuCard: React.FC<MenuCardProps> = ({ item, onOrder }) => {
  const renderSpiceLevel = () => {
    return (
      <div className="flex items-center gap-1">
        {[...Array(5)].map((_, i) => (
          <Flame
            key={i}
            className={`w-3 h-3 ${
              i < item.spice_level ? 'text-red-500' : 'text-gray-300'
            }`}
          />
        ))}
      </div>
    );
  };

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
      {/* Image */}
      <div className="relative h-48 overflow-hidden">
        <img
          src={item.image_url}
          alt={item.name}
          className="w-full h-full object-cover"
          onError={(e) => {
            (e.target as HTMLImageElement).src = `https://placehold.co/400x300/e65100/ffffff?text=${encodeURIComponent(item.name)}`;
          }}
        />
        {item.is_vegetarian && (
          <div className="absolute top-2 left-2 bg-green-500 text-white px-2 py-1 rounded-full text-xs flex items-center gap-1">
            <Leaf className="w-3 h-3" />
            Veg
          </div>
        )}
        <div className="absolute top-2 right-2 bg-white/90 px-2 py-1 rounded-full text-xs text-gray-600">
          {item.category}
        </div>
      </div>

      {/* Content */}
      <div className="p-4">
        <div className="flex justify-between items-start mb-2">
          <h3 className="text-lg font-bold text-gray-900">{item.name}</h3>
          <span className="text-lg font-bold text-orange-600">
            ₹{item.price.toFixed(0)}
          </span>
        </div>

        <p className="text-sm text-gray-600 mb-3 line-clamp-2">
          {item.description}
        </p>

        {/* Meta info */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-1 text-sm text-gray-500">
            <Clock className="w-4 h-4" />
            <span>{item.prep_time_minutes} mins</span>
          </div>
          {renderSpiceLevel()}
        </div>

        {/* Order Button */}
        <button
          onClick={() => onOrder(item.id)}
          className="w-full px-4 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-700 transition-colors font-medium"
        >
          Add to Order
        </button>
      </div>
    </div>
  );
};

export default MenuCard;
