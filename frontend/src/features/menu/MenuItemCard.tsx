import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { addItem, updateQuantity } from "@/features/cart/cartSlice";
import { useToast } from "@/components/common/Toast";
import type { MenuItem } from "@/api/menu";

interface Props {
  item: MenuItem;
}

export default function MenuItemCard({ item }: Props) {
  const dispatch = useAppDispatch();
  const { showToast } = useToast();
  const cartItem = useAppSelector((s) =>
    s.cart.items.find((i) => i.menuItemId === item.id)
  );

  const handleAdd = () => {
    dispatch(
      addItem({
        menuItemId: item.id,
        name: item.name,
        price: item.price,
        imageUrl: item.image_url,
      })
    );
    showToast(`${item.name} added to cart`, "success");
  };

  const handleQuantity = (delta: number) => {
    if (cartItem) {
      dispatch(
        updateQuantity({
          menuItemId: item.id,
          quantity: cartItem.quantity + delta,
        })
      );
    }
  };

  return (
    <div
      className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden flex flex-col"
      data-testid={`menu-item-card-${item.id}`}
    >
      {item.image_url && (
        <img
          src={item.image_url}
          alt={item.name}
          className="w-full h-40 object-cover"
        />
      )}
      {!item.image_url && (
        <div className="w-full h-40 bg-gray-100 flex items-center justify-center text-gray-400">
          No Image
        </div>
      )}
      <div className="p-4 flex-1 flex flex-col">
        <h3 className="font-semibold text-gray-800">{item.name}</h3>
        {item.description && (
          <p className="text-sm text-gray-500 mt-1 line-clamp-2">{item.description}</p>
        )}
        <div className="mt-auto pt-3 flex items-center justify-between">
          <span className="text-lg font-bold text-blue-600">
            {item.price.toLocaleString()}
          </span>
          {cartItem ? (
            <div className="flex items-center gap-2">
              <button
                onClick={() => handleQuantity(-1)}
                className="w-9 h-9 rounded-full bg-gray-200 text-gray-700 font-bold hover:bg-gray-300 min-w-[44px] min-h-[44px] flex items-center justify-center"
                data-testid={`menu-item-decrease-${item.id}`}
              >
                -
              </button>
              <span className="w-6 text-center font-semibold">{cartItem.quantity}</span>
              <button
                onClick={() => handleQuantity(1)}
                className="w-9 h-9 rounded-full bg-blue-600 text-white font-bold hover:bg-blue-700 min-w-[44px] min-h-[44px] flex items-center justify-center"
                data-testid={`menu-item-increase-${item.id}`}
              >
                +
              </button>
            </div>
          ) : (
            <button
              onClick={handleAdd}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 min-h-[44px]"
              data-testid={`menu-item-add-${item.id}`}
            >
              Add
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
