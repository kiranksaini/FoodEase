from app import app
from models.models import db, Category, Restaurant, FoodItem


with app.app_context():

    # ==========================================
    # CLEAR OLD SAMPLE DATA
    # ==========================================

    FoodItem.query.delete()
    Restaurant.query.delete()
    Category.query.delete()

    db.session.commit()


    # ==========================================
    # CATEGORIES
    # ==========================================

    pizza = Category(
        name="Pizza",
        description="Freshly baked pizzas with delicious toppings.",
        image="pizza.jpg"
    )

    burgers = Category(
        name="Burgers",
        description="Juicy burgers loaded with fresh ingredients.",
        image="burger.jpg"
    )

    indian = Category(
        name="Indian",
        description="Authentic Indian dishes full of rich flavours.",
        image="indian.jpg"
    )

    chinese = Category(
        name="Chinese",
        description="Popular Chinese dishes prepared fresh.",
        image="chinese.jpg"
    )

    desserts = Category(
        name="Desserts",
        description="Sweet treats to complete your meal.",
        image="dessert.jpg"
    )

    db.session.add_all([
        pizza,
        burgers,
        indian,
        chinese,
        desserts
    ])

    db.session.commit()


    # ==========================================
    # RESTAURANTS
    # ==========================================

    pizza_palace = Restaurant(
        name="Pizza Palace",
        description="A paradise for freshly baked pizzas.",
        address="Model Town",
        phone="9876543210",
        image="pizza_palace.jpg",
        rating=4.6,
        delivery_time="25-35 min"
    )

    burger_hub = Restaurant(
        name="Burger Hub",
        description="Classic and loaded burgers made fresh.",
        address="Civil Lines",
        phone="9876543211",
        image="burger_hub.jpg",
        rating=4.5,
        delivery_time="20-30 min"
    )

    spice_garden = Restaurant(
        name="Spice Garden",
        description="Authentic Indian food with traditional flavours.",
        address="Railway Road",
        phone="9876543212",
        image="spice_garden.jpg",
        rating=4.7,
        delivery_time="30-40 min"
    )

    chinese_bowl = Restaurant(
        name="Chinese Bowl",
        description="Delicious noodles, rice and Chinese favourites.",
        address="Green Avenue",
        phone="9876543213",
        image="chinese_bowl.jpg",
        rating=4.4,
        delivery_time="25-35 min"
    )

    sweet_cravings = Restaurant(
        name="Sweet Cravings",
        description="Delicious desserts and sweet treats.",
        address="City Centre",
        phone="9876543214",
        image="sweet_cravings.jpg",
        rating=4.8,
        delivery_time="20-30 min"
    )

    db.session.add_all([
        pizza_palace,
        burger_hub,
        spice_garden,
        chinese_bowl,
        sweet_cravings
    ])

    db.session.commit()


    # ==========================================
    # PIZZA MENU
    # ==========================================

    pizza_items = [

        FoodItem(
            name="Margherita Pizza",
            description="Classic pizza with tomato, mozzarella and basil.",
            price=249,
            image="margherita.jpg",
            is_vegetarian=True,
            restaurant_id=pizza_palace.id,
            category_id=pizza.id
        ),

        FoodItem(
            name="Farmhouse Pizza",
            description="Loaded with onion, capsicum, tomato and mushrooms.",
            price=349,
            image="farmhouse.jpg",
            is_vegetarian=True,
            restaurant_id=pizza_palace.id,
            category_id=pizza.id
        ),

        FoodItem(
            name="Cheese Burst Pizza",
            description="Extra cheesy pizza with a delicious cheese-filled crust.",
            price=399,
            image="cheese_burst.jpg",
            is_vegetarian=True,
            restaurant_id=pizza_palace.id,
            category_id=pizza.id
        )
    ]


    # ==========================================
    # BURGER MENU
    # ==========================================

    burger_items = [

        FoodItem(
            name="Classic Veg Burger",
            description="Crispy vegetable patty with lettuce and special sauce.",
            price=149,
            image="veg_burger.jpg",
            is_vegetarian=True,
            restaurant_id=burger_hub.id,
            category_id=burgers.id
        ),

        FoodItem(
            name="Cheese Burger",
            description="Juicy burger topped with melted cheese.",
            price=199,
            image="cheese_burger.jpg",
            is_vegetarian=True,
            restaurant_id=burger_hub.id,
            category_id=burgers.id
        ),

        FoodItem(
            name="Double Patty Burger",
            description="Two delicious patties with fresh vegetables and sauce.",
            price=249,
            image="double_burger.jpg",
            is_vegetarian=True,
            restaurant_id=burger_hub.id,
            category_id=burgers.id
        )
    ]


    # ==========================================
    # INDIAN MENU
    # ==========================================

    indian_items = [

        FoodItem(
            name="Paneer Butter Masala",
            description="Soft paneer cooked in a creamy tomato gravy.",
            price=279,
            image="paneer.jpg",
            is_vegetarian=True,
            restaurant_id=spice_garden.id,
            category_id=indian.id
        ),

        FoodItem(
            name="Dal Makhani",
            description="Slow-cooked black lentils with butter and cream.",
            price=229,
            image="dal_makhani.jpg",
            is_vegetarian=True,
            restaurant_id=spice_garden.id,
            category_id=indian.id
        ),

        FoodItem(
            name="Chole Bhature",
            description="Spicy chickpeas served with fluffy bhature.",
            price=179,
            image="chole_bhature.jpg",
            is_vegetarian=True,
            restaurant_id=spice_garden.id,
            category_id=indian.id
        )
    ]


    # ==========================================
    # CHINESE MENU
    # ==========================================

    chinese_items = [

        FoodItem(
            name="Veg Hakka Noodles",
            description="Stir-fried noodles with fresh vegetables.",
            price=189,
            image="hakka_noodles.jpg",
            is_vegetarian=True,
            restaurant_id=chinese_bowl.id,
            category_id=chinese.id
        ),

        FoodItem(
            name="Veg Fried Rice",
            description="Fragrant fried rice tossed with vegetables.",
            price=179,
            image="fried_rice.jpg",
            is_vegetarian=True,
            restaurant_id=chinese_bowl.id,
            category_id=chinese.id
        ),

        FoodItem(
            name="Chilli Paneer",
            description="Crispy paneer tossed in spicy Chinese sauce.",
            price=229,
            image="chilli_paneer.jpg",
            is_vegetarian=True,
            restaurant_id=chinese_bowl.id,
            category_id=chinese.id
        )
    ]


    # ==========================================
    # DESSERT MENU
    # ==========================================

    dessert_items = [

        FoodItem(
            name="Chocolate Brownie",
            description="Warm chocolate brownie with a rich chocolate flavour.",
            price=129,
            image="brownie.jpg",
            is_vegetarian=True,
            restaurant_id=sweet_cravings.id,
            category_id=desserts.id
        ),

        FoodItem(
            name="Chocolate Cake",
            description="Soft and creamy chocolate cake.",
            price=159,
            image="chocolate_cake.jpg",
            is_vegetarian=True,
            restaurant_id=sweet_cravings.id,
            category_id=desserts.id
        ),

        FoodItem(
            name="Gulab Jamun",
            description="Soft milk-solid dumplings soaked in sugar syrup.",
            price=99,
            image="gulab_jamun.jpg",
            is_vegetarian=True,
            restaurant_id=sweet_cravings.id,
            category_id=desserts.id
        )
    ]


    # ==========================================
    # SAVE FOOD ITEMS
    # ==========================================

    db.session.add_all(
        pizza_items +
        burger_items +
        indian_items +
        chinese_items +
        dessert_items
    )

    db.session.commit()


    print("=" * 60)
    print("FOODEASE DATABASE SEEDED SUCCESSFULLY")
    print("=" * 60)

    print("Categories :", Category.query.count())
    print("Restaurants:", Restaurant.query.count())
    print("Food Items :", FoodItem.query.count())

    print("=" * 60)