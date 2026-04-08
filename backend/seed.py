"""Seed demo data for local development."""
import asyncio

from app.database import engine, async_session_factory
from app.models import Base, Store, Admin, Table, Category, MenuItem
from app.auth.service import AuthService


async def seed():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created.")

    async with async_session_factory() as s:
        # Check if already seeded
        from sqlalchemy import select, func
        count = (await s.execute(select(func.count(Store.id)))).scalar_one()
        if count > 0:
            print("Database already seeded. Skipping.")
            return

        store = Store(name="Demo Restaurant", address="123 Main St", phone="010-1234-5678", business_hours="09:00-22:00")
        s.add(store)
        await s.flush()

        s.add(Admin(store_id=store.id, username="admin", password_hash=AuthService.hash_password("admin1234")))

        for i in range(1, 6):
            s.add(Table(store_id=store.id, table_number=i, password_hash=AuthService.hash_password("table1234")))

        drinks = Category(store_id=store.id, name="Drinks", display_order=0)
        food = Category(store_id=store.id, name="Food", display_order=1)
        desserts = Category(store_id=store.id, name="Desserts", display_order=2)
        s.add_all([drinks, food, desserts])
        await s.flush()

        items = [
            # Drinks
            MenuItem(store_id=store.id, category_id=drinks.id, name="Americano", price=4500, description="Hot brewed coffee", display_order=0),
            MenuItem(store_id=store.id, category_id=drinks.id, name="Cafe Latte", price=5500, description="Espresso with steamed milk", display_order=1),
            MenuItem(store_id=store.id, category_id=drinks.id, name="Cappuccino", price=5000, description="Rich espresso with foamy steamed milk", display_order=2),
            MenuItem(store_id=store.id, category_id=drinks.id, name="Iced Americano", price=4500, description="Cold brewed iced coffee", display_order=3),
            MenuItem(store_id=store.id, category_id=drinks.id, name="Matcha Latte", price=5500, description="Japanese green tea with milk", display_order=4),
            MenuItem(store_id=store.id, category_id=drinks.id, name="Orange Juice", price=4000, description="Freshly squeezed orange juice", display_order=5),
            MenuItem(store_id=store.id, category_id=drinks.id, name="Smoothie", price=6000, description="Mixed berry smoothie", display_order=6),
            # Food
            MenuItem(store_id=store.id, category_id=food.id, name="Pasta", price=12000, description="Tomato basil pasta", display_order=0),
            MenuItem(store_id=store.id, category_id=food.id, name="Steak", price=25000, description="Grilled ribeye steak", display_order=1),
            MenuItem(store_id=store.id, category_id=food.id, name="Caesar Salad", price=9000, description="Crispy romaine with parmesan and croutons", display_order=2),
            MenuItem(store_id=store.id, category_id=food.id, name="Burger", price=13000, description="Angus beef burger with cheese and fries", display_order=3),
            MenuItem(store_id=store.id, category_id=food.id, name="Pizza Margherita", price=14000, description="Classic tomato, mozzarella, and basil", display_order=4),
            MenuItem(store_id=store.id, category_id=food.id, name="Grilled Salmon", price=22000, description="Atlantic salmon with lemon butter sauce", display_order=5),
            MenuItem(store_id=store.id, category_id=food.id, name="Chicken Wings", price=11000, description="Crispy fried wings with spicy sauce", display_order=6),
            MenuItem(store_id=store.id, category_id=food.id, name="Bibimbap", price=11000, description="Korean mixed rice with vegetables and egg", display_order=7),
            MenuItem(store_id=store.id, category_id=food.id, name="Ramen", price=12000, description="Japanese tonkotsu pork bone broth ramen", display_order=8),
            # Desserts
            MenuItem(store_id=store.id, category_id=desserts.id, name="Cheesecake", price=7000, description="New York style creamy cheesecake", display_order=0),
            MenuItem(store_id=store.id, category_id=desserts.id, name="Tiramisu", price=8000, description="Classic Italian coffee-flavored dessert", display_order=1),
            MenuItem(store_id=store.id, category_id=desserts.id, name="Chocolate Cake", price=7500, description="Rich dark chocolate layer cake", display_order=2),
            MenuItem(store_id=store.id, category_id=desserts.id, name="Ice Cream", price=5000, description="Three scoops of artisan gelato", display_order=3),
            MenuItem(store_id=store.id, category_id=desserts.id, name="Creme Brulee", price=8500, description="French vanilla custard with caramelized sugar", display_order=4),
            MenuItem(store_id=store.id, category_id=desserts.id, name="Fruit Tart", price=7000, description="Fresh seasonal fruit on pastry cream", display_order=5),
            MenuItem(store_id=store.id, category_id=desserts.id, name="Macarons", price=6000, description="Assorted French macarons (6 pieces)", display_order=6),
        ]
        s.add_all(items)
        await s.commit()

        print(f"Seeded: Store '{store.name}' (ID: {store.id})")
        print(f"  Admin: admin / admin1234")
        print(f"  Tables: 1-5 (password: table1234)")
        print(f"  Menu: {len(items)} items across 3 categories")


if __name__ == "__main__":
    asyncio.run(seed())
