
from flask import Flask, render_template
from flask_login import LoginManager , current_user

from sqlalchemy import inspect
from extensions import mail
from config import Config
from models.models import db, User, Order, OrderItem, Category
from routes.auth import auth
from routes.customer import customer
from routes.admin import admin
from dotenv import load_dotenv
load_dotenv()


# Create Flask application
app = Flask(__name__)

# Load configuration
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize email service
mail.init_app(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)

login_manager.login_view = "auth.login"


# Load logged-in user
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Main route
@app.route("/")
def home():

    # Fetch all categories from the database
    categories = Category.query.order_by(
        Category.name.asc()
    ).all()

    # Category icons
    category_icons = {
        "pizza": "🍕",
        "burger": "🍔",
        "burgers": "🍔",
        "indian": "🍛",
        "noodles": "🍜",
        "dessert": "🍰",
        "desserts": "🍰",
        "chinese": "🥡",
        "sandwich": "🥪",
        "sandwiches": "🥪",
        "beverages": "🥤",
        "drinks": "🥤",
        "ice cream": "🍨",
        "seafood": "🍤",
        "salad": "🥗",
        "salads": "🥗",
        "fast food": "🍟",
        "pasta": "🍝",
        "cake": "🎂",
        "cakes": "🎂",
        "Biryani": "🍛",
        "biryani": "🍛",
        "Soups": "🥣",
        "soups": "🥣",
        "chicken": "🍗",    
    }

    # Category descriptions
    category_descriptions = {
        "pizza": "Cheesy and delicious",
        "burger": "Fresh and flavorful",
        "burgers": "Fresh and flavorful",
        "indian": "Traditional flavors",
        "noodles": "Hot and tasty",
        "dessert": "Sweet treats",
        "desserts": "Sweet treats",
        "chinese": "Delicious Chinese flavors",
        "sandwich": "Fresh and tasty bites",
        "sandwiches": "Fresh and tasty bites",
        "beverages": "Refreshing drinks",
        "drinks": "Refreshing drinks",
        "ice cream": "Cool and creamy treats",
        "seafood": "Fresh seafood delights",
        "salad": "Fresh and healthy choices",
        "salads": "Fresh and healthy choices",
        "fast food": "Quick and tasty meals",
        "pasta": "Delicious Italian flavors",
        "cake": "Soft and sweet delights",
        "cakes": "Soft and sweet delights"
    }

    category_cards = []

    # Generate cards dynamically for every database category
    for category in categories:

        category_name = category.name.strip()
        normalized_name = category_name.lower()

        category_cards.append({
            "name": category_name,
            "icon": category_icons.get(normalized_name, "🍽️"),
            "description": category_descriptions.get(
                normalized_name,
                "Explore delicious food choices"
            ),
            "category": category
        })

    return render_template(
        "index.html",
        category_cards=category_cards
    )


# Register blueprints
app.register_blueprint(auth)
app.register_blueprint(customer)
app.register_blueprint(admin)


# Create and update database
with app.app_context():

    db.create_all()

    # Check whether saved_address column exists
    inspector = inspect(db.engine)

    user_columns = [
        column["name"]
        for column in inspector.get_columns("users")
    ]

    # Add column only if it doesn't already exist
    if "saved_address" not in user_columns:

        with db.engine.begin() as connection:

            connection.exec_driver_sql(
                "ALTER TABLE users ADD COLUMN saved_address TEXT"
            )

        print("Saved address column added successfully!")

    else:
        print("Saved address column already exists!")


# Run application
if __name__ == "__main__":
    app.run(debug=True)