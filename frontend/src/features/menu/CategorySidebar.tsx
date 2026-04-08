import { useAppDispatch, useAppSelector } from "@/app/hooks";
import { selectCategory } from "./menuSlice";

export default function CategorySidebar() {
  const dispatch = useAppDispatch();
  const { categories, selectedCategoryId } = useAppSelector((s) => s.menu);

  return (
    <nav
      className="w-48 bg-white border-r border-gray-200 overflow-y-auto shrink-0"
      data-testid="category-sidebar"
    >
      <ul className="py-2">
        {categories.map((cat) => (
          <li key={cat.id}>
            <button
              onClick={() => dispatch(selectCategory(cat.id))}
              className={`w-full text-left px-4 py-3 text-sm font-medium min-h-[44px] transition-colors ${
                selectedCategoryId === cat.id
                  ? "bg-blue-50 text-blue-700 border-r-2 border-blue-600"
                  : "text-gray-600 hover:bg-gray-50"
              }`}
              data-testid={`category-item-${cat.id}`}
            >
              {cat.name}
            </button>
          </li>
        ))}
      </ul>
    </nav>
  );
}
