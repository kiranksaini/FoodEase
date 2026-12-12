from app import app
from models.models import db, Restaurant, Category, FoodItem


def add_sample_data():
    with app.app_context():

        # Create tables if they do not exist
        db.create_all()

        # Create food categories
        category_names = [
            "Burgers",
            "Pizza",
            "Chicken",
            "Biryani",
            "Drinks"
        ]

        categories = {}

        for name in category_names:
            category = Category.query.filter_by(name=name).first()

            if category is None:
                category = Category(
                    name=name,
                    description=f"Delicious {name.lower()} options"
                )
                db.session.add(category)

            categories[name] = category

        db.session.flush()

        # Restaurant and menu data
        restaurant_data = [
            {
                "name": "KFC",
                "description": "Fried chicken, burgers and chicken meals",
                "address": "Main Market",
                "phone": "9876500001",
                "rating": 4.3,
                "delivery_time": "25-35 min",
                "foods": [
                    ("Zinger Burger", 199, "Burgers"),
                    ("Chicken Burger", 149, "Burgers"),
                    ("Hot Wings", 179, "Chicken"),
                    ("Popcorn Chicken", 159, "Chicken"),
                    ("Chicken Strips", 189, "Chicken")
                ]
            },
            {
                "name": "Dominos",
                "description": "Pizza, garlic bread and cheesy sides",
                "address": "City Centre",
                "phone": "9876500002",
                "rating": 4.2,
                "delivery_time": "30-40 min",
                "foods": [
                    ("Margherita Pizza", 199, "Pizza"),
                    ("Farmhouse Pizza", 349, "Pizza"),
                    ("Cheese Burst Pizza", 299, "Pizza"),
                    ("Garlic Bread", 129, "Pizza"),
                    ("Cold Drink", 59, "Drinks")
                ]
            },
            {
                "name": "Burger King",
                "description": "Burgers, fries and refreshing drinks",
                "address": "Market Road",
                "phone": "9876500003",
                "rating": 4.1,
                "delivery_time": "20-30 min",
                "foods": [
                    ("Veg Whopper", 179, "Burgers"),
                    ("Chicken Burger", 199, "Burgers"),
                    ("French Fries", 99, "Burgers"),
                    ("Veg Burger", 119, "Burgers"),
                    ("Cold Drink", 59, "Drinks")
                ]
            },
            {
                "name": "Biryani House",
                "description": "Aromatic biryani and Indian meals",
                "address": "Model Town",
                "phone": "9876500004",
                "rating": 4.4,
                "delivery_time": "30-45 min",
                "foods": [
                    ("Chicken Biryani", 249, "Biryani"),
                    ("Veg Biryani", 179, "Biryani"),
                    ("Paneer Biryani", 199, "Biryani"),
                    ("Chicken Meal", 299, "Chicken")
                ]
            },
            {
                "name": "Pizza Hut",
                "description": "Pizzas, sides and cheesy favourites",
                "address": "Central Market",
                "phone": "9876500005",
                "rating": 4.0,
                "delivery_time": "30-45 min",
                "foods": [
                    ("Cheese Pizza", 229, "Pizza"),
                    ("Veggie Pizza", 279, "Pizza"),
                    ("Paneer Pizza", 319, "Pizza"),
                    ("Garlic Bread", 139, "Pizza")
                ]
            }
        ]

        added_restaurants = 0
        added_foods = 0

        for item in restaurant_data:

            restaurant = Restaurant.query.filter_by(
                name=item["name"]
            ).first()

            if restaurant is None:
                restaurant = Restaurant(
                    name=item["name"],
                    description=item["description"],
                    address=item["address"],
                    phone=item["phone"],
                    rating=item["rating"],
                    delivery_time=item["delivery_time"],
                    is_active=True
                )

                db.session.add(restaurant)
                db.session.flush()

                added_restaurants += 1

            else:
                restaurant.is_active = True

            for food_name, price, category_name in item["foods"]:

                existing_food = FoodItem.query.filter_by(
                    restaurant_id=restaurant.id,
                    name=food_name
                ).first()

                if existing_food is None:
                    food = FoodItem(
                        name=food_name,
                        description=f"Freshly prepared {food_name.lower()}",
                        price=price,
                        is_vegetarian=(
                            category_name not in ["Chicken"]
                            and "chicken" not in food_name.lower()
                            and "wings" not in food_name.lower()
                        ),
                        is_available=True,
                        restaurant_id=restaurant.id,
                        category_id=categories[category_name].id
                    )

                    db.session.add(food)
                    added_foods += 1

        db.session.commit()

        print("\n================================")
        print("FoodEase sample data added!")
        print("================================")
        print(f"New restaurants added: {added_restaurants}")
        print(f"New food items added: {added_foods}")
        print(f"Total restaurants: {Restaurant.query.count()}")
        print(f"Total food items: {FoodItem.query.count()}")
        print("================================\n")


if __name__ == "__main__":
    add_sample_data()