from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime


db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )
    # Saved delivery address
    saved_address = db.Column(
    db.Text,
    nullable=True
)
    # Customer profile picture
    profile_image = db.Column(
    db.String(255),
    nullable=True
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(30),
        nullable=False,
        default="customer"
    )

    # Gmail verification
    email_verified = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    verification_token = db.Column(
        db.String(255),
        unique=True,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    orders = db.relationship(
    "Order",
    backref="customer",
    lazy=True
    )
    def __repr__(self):
        return f"<User {self.email}>"

class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    image = db.Column(
        db.String(255),
        nullable=True
    )

    # Relationship with food items
    food_items = db.relationship(
        "FoodItem",
        backref="category",
        lazy=True
    )

    def __repr__(self):
        return f"<Category {self.name}>"


# =========================
# RESTAURANT MODEL
# =========================

class Restaurant(db.Model):
    __tablename__ = "restaurants"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    address = db.Column(
        db.String(255),
        nullable=True
    )

    phone = db.Column(
        db.String(20),
        nullable=True
    )

    image = db.Column(
        db.String(255),
        nullable=True
    )

    rating = db.Column(
        db.Float,
        default=4.0
    )

    delivery_time = db.Column(
        db.String(50),
        default="30-40 min"
    )

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationship with food items
    food_items = db.relationship(
        "FoodItem",
        backref="restaurant",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Restaurant {self.name}>"


# =========================
# FOOD ITEM MODEL
# =========================

class FoodItem(db.Model):
    __tablename__ = "food_items"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    price = db.Column(
        db.Float,
        nullable=False
    )

    image = db.Column(
        db.String(255),
        nullable=True
    )

    is_vegetarian = db.Column(
        db.Boolean,
        default=True
    )

    is_available = db.Column(
        db.Boolean,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Restaurant relationship
    restaurant_id = db.Column(
        db.Integer,
        db.ForeignKey("restaurants.id"),
        nullable=False
    )

    # Category relationship
    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False
    )

    def __repr__(self):
        return f"<FoodItem {self.name}>"
    


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)

    # Customer information
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    customer_name = db.Column(db.String(100), nullable=False)
    customer_email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    delivery_address = db.Column(db.Text, nullable=False)

    # Order information
    total_amount = db.Column(db.Float, nullable=False, default=0.0)

    status = db.Column(
        db.String(30),
        nullable=False,
        default="Pending"
    )

    payment_method = db.Column(
        db.String(30),
        nullable=False,
        default="Cash on Delivery"
    )

    payment_status = db.Column(
        db.String(30),
        nullable=False,
        default="Pending"
    )

    # Razorpay payment details
    razorpay_order_id = db.Column(
        db.String(100),
        nullable=True
    )

    razorpay_payment_id = db.Column(
        db.String(100),
        nullable=True
    )
    
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    # Relationship with order items
    items = db.relationship(
        "OrderItem",
        backref="order",
        cascade="all, delete-orphan",
        lazy=True
    )


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id"),
        nullable=False
    )

    food_id = db.Column(
        db.Integer,
        db.ForeignKey("food_items.id"),
        nullable=False
    )

    quantity = db.Column(db.Integer, nullable=False, default=1)

    price = db.Column(db.Float, nullable=False)

    subtotal = db.Column(db.Float, nullable=False)
    
    food = db.relationship(
    "FoodItem",
    backref="order_items"
)
    
    