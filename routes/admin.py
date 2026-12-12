
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user
from models.models import (
    db,
    User,
    Category,
    Restaurant,
    FoodItem,
    Order,
    OrderItem
)


# =========================================================
# ADMIN BLUEPRINT
# =========================================================

admin = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# =========================================================
# ADMIN ACCESS CHECK
# =========================================================

def admin_required(view_function):
    """
    Allow access only to logged-in users
    whose role is admin.
    """

    from functools import wraps

    @wraps(view_function)
    @login_required
    def wrapped_view(*args, **kwargs):

        if current_user.role != "admin":
            flash(
                "Access denied. Admin privileges required.",
                "error"
            )

            return redirect(url_for("customer.explore"))

        return view_function(*args, **kwargs)

    return wrapped_view


# =========================================================
# ADMIN DASHBOARD
# =========================================================


@admin.route("/")
@admin_required
def dashboard():

    # User Statistics
    total_users = User.query.count()

    total_customers = User.query.filter_by(
        role="customer"
    ).count()

    total_admins = User.query.filter_by(
        role="admin"
    ).count()

    # Restaurant Statistics
    total_restaurants = Restaurant.query.count()

    active_restaurants = Restaurant.query.filter_by(
        is_active=True
    ).count()

    # Category Statistics
    total_categories = Category.query.count()

    # Food Statistics
    total_food_items = FoodItem.query.count()

    available_food_items = FoodItem.query.filter_by(
        is_available=True
    ).count()

    # Order Statistics
    total_orders = Order.query.count()

    pending_orders = Order.query.filter_by(
        status="Pending"
    ).count()

    delivered_orders = Order.query.filter_by(
        status="Delivered"
    ).count()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_customers=total_customers,
        total_admins=total_admins,
        total_restaurants=total_restaurants,
        active_restaurants=active_restaurants,
        total_categories=total_categories,
        total_food_items=total_food_items,
        available_food_items=available_food_items,
        total_orders=total_orders,
        pending_orders=pending_orders,
        delivered_orders=delivered_orders
    )


# =========================================================
# USER MANAGEMENT
# =========================================================

@admin.route("/users")
@admin_required
def users():

    all_users = User.query.order_by(
        User.created_at.desc()
    ).all()

    return render_template(
        "admin/users.html",
        users=all_users
    )


# =========================================================
# CHANGE USER ROLE
# =========================================================

@admin.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def change_user_role(user_id):

    user = User.query.get_or_404(user_id)

    new_role = request.form.get(
        "role",
        "customer"
    )

    if new_role not in ["customer", "admin"]:
        flash(
            "Invalid role selected.",
            "error"
        )

        return redirect(
            url_for("admin.users")
        )

    # Prevent admin from changing their own role
    if user.id == current_user.id:
        flash(
            "You cannot change your own admin role.",
            "error"
        )

        return redirect(
            url_for("admin.users")
        )

    user.role = new_role

    db.session.commit()

    flash(
        f"{user.name}'s role has been changed to {new_role}.",
        "success"
    )

    return redirect(
        url_for("admin.users")
    )


# =========================================================
# DELETE USER
# =========================================================

@admin.route("/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_user(user_id):

    user = User.query.get_or_404(user_id)

    # Prevent deleting yourself
    if user.id == current_user.id:

        flash(
            "You cannot delete your own account.",
            "error"
        )

        return redirect(
            url_for("admin.users")
        )

    db.session.delete(user)
    db.session.commit()

    flash(
        "User deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.users")
    )


# =========================================================
# RESTAURANT MANAGEMENT
# =========================================================

@admin.route("/restaurants")
@admin_required
def restaurants():

    all_restaurants = Restaurant.query.order_by(
        Restaurant.created_at.desc()
    ).all()

    return render_template(
        "admin/restaurants.html",
        restaurants=all_restaurants
    )


# =========================================================
# ADD RESTAURANT
# =========================================================

@admin.route("/restaurants/add", methods=["GET", "POST"])
@admin_required
def add_restaurant():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        address = request.form.get(
            "address",
            ""
        ).strip()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        image = request.form.get(
            "image",
            ""
        ).strip()

        rating = request.form.get(
            "rating",
            "4.0"
        )

        delivery_time = request.form.get(
            "delivery_time",
            "30-40 min"
        ).strip()

        if not name:

            flash(
                "Restaurant name is required.",
                "error"
            )

            return redirect(
                url_for("admin.add_restaurant")
            )

        try:
            rating = float(rating)

        except ValueError:

            rating = 4.0

        restaurant = Restaurant(
            name=name,
            description=description,
            address=address,
            phone=phone,
            image=image,
            rating=rating,
            delivery_time=delivery_time,
            is_active=True
        )

        db.session.add(restaurant)
        db.session.commit()

        flash(
            "Restaurant added successfully.",
            "success"
        )

        return redirect(
            url_for("admin.restaurants")
        )

    return render_template(
        "admin/add_restaurant.html"
    )


# =========================================================
# EDIT RESTAURANT
# =========================================================

@admin.route(
    "/restaurants/<int:restaurant_id>/edit",
    methods=["GET", "POST"]
)
@admin_required
def edit_restaurant(restaurant_id):

    restaurant = Restaurant.query.get_or_404(
        restaurant_id
    )

    if request.method == "POST":

        restaurant.name = request.form.get(
            "name",
            ""
        ).strip()

        restaurant.description = request.form.get(
            "description",
            ""
        ).strip()

        restaurant.address = request.form.get(
            "address",
            ""
        ).strip()

        restaurant.phone = request.form.get(
            "phone",
            ""
        ).strip()

        restaurant.image = request.form.get(
            "image",
            ""
        ).strip()

        restaurant.delivery_time = request.form.get(
            "delivery_time",
            "30-40 min"
        ).strip()

        try:

            restaurant.rating = float(
                request.form.get(
                    "rating",
                    "4.0"
                )
            )

        except ValueError:

            restaurant.rating = 4.0

        db.session.commit()

        flash(
            "Restaurant updated successfully.",
            "success"
        )

        return redirect(
            url_for("admin.restaurants")
        )

    return render_template(
        "admin/edit_restaurant.html",
        restaurant=restaurant
    )


# =========================================================
# ACTIVATE / DEACTIVATE RESTAURANT
# =========================================================

@admin.route(
    "/restaurants/<int:restaurant_id>/toggle",
    methods=["POST"]
)
@admin_required
def toggle_restaurant(restaurant_id):

    restaurant = Restaurant.query.get_or_404(
        restaurant_id
    )

    restaurant.is_active = not restaurant.is_active

    db.session.commit()

    if restaurant.is_active:

        flash(
            f"{restaurant.name} is now active.",
            "success"
        )

    else:

        flash(
            f"{restaurant.name} has been deactivated.",
            "success"
        )

    return redirect(
        url_for("admin.restaurants")
    )


# =========================================================
# DELETE RESTAURANT
# =========================================================

@admin.route(
    "/restaurants/<int:restaurant_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_restaurant(restaurant_id):

    restaurant = Restaurant.query.get_or_404(
        restaurant_id
    )

    db.session.delete(restaurant)
    db.session.commit()

    flash(
        "Restaurant deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.restaurants")
    )


# =========================================================
# CATEGORY MANAGEMENT
# =========================================================

@admin.route("/categories")
@admin_required
def categories():

    all_categories = Category.query.order_by(
        Category.name.asc()
    ).all()

    return render_template(
        "admin/categories.html",
        categories=all_categories
    )


# =========================================================
# ADD CATEGORY
# =========================================================

@admin.route(
    "/categories/add",
    methods=["GET", "POST"]
)
@admin_required
def add_category():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        image = request.form.get(
            "image",
            ""
        ).strip()

        if not name:

            flash(
                "Category name is required.",
                "error"
            )

            return redirect(
                url_for("admin.add_category")
            )

        existing_category = Category.query.filter_by(
            name=name
        ).first()

        if existing_category:

            flash(
                "This category already exists.",
                "error"
            )

            return redirect(
                url_for("admin.add_category")
            )

        category = Category(
            name=name,
            description=description,
            image=image
        )

        db.session.add(category)
        db.session.commit()

        flash(
            "Category added successfully.",
            "success"
        )

        return redirect(
            url_for("admin.categories")
        )

    return render_template(
        "admin/add_category.html"
    )


# =========================================================
# DELETE CATEGORY
# =========================================================

@admin.route(
    "/categories/<int:category_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_category(category_id):

    category = Category.query.get_or_404(
        category_id
    )

    if category.food_items:

        flash(
            "Cannot delete a category that contains food items.",
            "error"
        )

        return redirect(
            url_for("admin.categories")
        )

    db.session.delete(category)
    db.session.commit()

    flash(
        "Category deleted successfully.",
        "success"
    )

    return redirect(
        url_for("admin.categories")
    )


# =========================================================
# FOOD ITEM MANAGEMENT
# =========================================================

@admin.route("/food-items")
@admin_required
def food_items():

    all_food_items = FoodItem.query.order_by(
        FoodItem.created_at.desc()
    ).all()

    return render_template(
        "admin/food_items.html",
        food_items=all_food_items
    )


# =========================================================
# ADD FOOD ITEM
# =========================================================

@admin.route(
    "/food-items/add",
    methods=["GET", "POST"]
)
@admin_required
def add_food_item():

    restaurants = Restaurant.query.filter_by(
        is_active=True
    ).all()

    categories = Category.query.order_by(
        Category.name.asc()
    ).all()

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        price = request.form.get(
            "price",
            ""
        )

        image = request.form.get(
            "image",
            ""
        ).strip()

        restaurant_id = request.form.get(
            "restaurant_id"
        )

        category_id = request.form.get(
            "category_id"
        )

        is_vegetarian = (
            request.form.get("is_vegetarian")
            == "on"
        )

        if not name or not price or not restaurant_id or not category_id:

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("admin.add_food_item")
            )

        try:

            price = float(price)
            restaurant_id = int(restaurant_id)
            category_id = int(category_id)

        except ValueError:

            flash(
                "Invalid price, restaurant or category.",
                "error"
            )

            return redirect(
                url_for("admin.add_food_item")
            )

        food_item = FoodItem(
            name=name,
            description=description,
            price=price,
            image=image,
            is_vegetarian=is_vegetarian,
            is_available=True,
            restaurant_id=restaurant_id,
            category_id=category_id
        )

        db.session.add(food_item)
        db.session.commit()

        flash(
            "Food item added successfully.",
            "success"
        )

        return redirect(
            url_for("admin.food_items")
        )

    return render_template(
        "admin/add_food_item.html",
        restaurants=restaurants,
        categories=categories
    )


# =========================================================
# DELETE FOOD ITEM
# =========================================================

@admin.route(
    "/food-items/<int:food_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_food_item(food_id):

    food_item = FoodItem.query.get_or_404(food_id)

    # Check whether this food item exists in previous orders
    if food_item.order_items:

        flash(
            f'"{food_item.name}" cannot be deleted because it exists in previous customer orders. You can mark it unavailable instead.',
            "warning"
        )

        return redirect(url_for("admin.food_items"))

    # Delete only if the food item has no order history
    db.session.delete(food_item)
    db.session.commit()

    flash(
        f'"{food_item.name}" deleted successfully.',
        "success"
    )

    return redirect(url_for("admin.food_items"))

# =========================================================
# EDIT FOOD ITEM
# =========================================================

@admin.route(
    "/food-items/<int:food_id>/edit",
    methods=["GET", "POST"]
)
@admin_required
def edit_food_item(food_id):

    food_item = FoodItem.query.get_or_404(food_id)

    restaurants = Restaurant.query.filter_by(
        is_active=True
    ).all()

    categories = Category.query.order_by(
        Category.name.asc()
    ).all()

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        price = request.form.get(
            "price",
            ""
        )

        image = request.form.get(
            "image",
            ""
        ).strip()

        restaurant_id = request.form.get(
            "restaurant_id"
        )

        category_id = request.form.get(
            "category_id"
        )

        is_vegetarian = (
            request.form.get("is_vegetarian") == "on"
        )

        if not name or not price or not restaurant_id or not category_id:

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for(
                    "admin.edit_food_item",
                    food_id=food_item.id
                )
            )

        try:

            price = float(price)
            restaurant_id = int(restaurant_id)
            category_id = int(category_id)

        except ValueError:

            flash(
                "Invalid price, restaurant or category.",
                "error"
            )

            return redirect(
                url_for(
                    "admin.edit_food_item",
                    food_id=food_item.id
                )
            )

        if price <= 0:

            flash(
                "Price must be greater than zero.",
                "error"
            )

            return redirect(
                url_for(
                    "admin.edit_food_item",
                    food_id=food_item.id
                )
            )

        restaurant = Restaurant.query.get(
            restaurant_id
        )

        category = Category.query.get(
            category_id
        )

        if not restaurant or not restaurant.is_active or not category:

            flash(
                "Please select a valid restaurant and category.",
                "error"
            )

            return redirect(
                url_for(
                    "admin.edit_food_item",
                    food_id=food_item.id
                )
            )

        # Update existing food item details

        food_item.name = name
        food_item.description = description
        food_item.price = price
        food_item.image = image
        food_item.restaurant_id = restaurant_id
        food_item.category_id = category_id
        food_item.is_vegetarian = is_vegetarian

        db.session.commit()

        flash(
            "Food item updated successfully.",
            "success"
        )

        return redirect(
            url_for("admin.food_items")
        )

    return render_template(
        "admin/edit_food_item.html",
        food_item=food_item,
        restaurants=restaurants,
        categories=categories
    )
    
# =========================================================
# TOGGLE FOOD AVAILABILITY
# =========================================================

@admin.route(
    "/food-items/<int:food_id>/toggle",
    methods=["POST"]
)
@admin_required
def toggle_food_item(food_id):

    food_item = FoodItem.query.get_or_404(
        food_id
    )

    food_item.is_available = not food_item.is_available

    db.session.commit()

    if food_item.is_available:

        flash(
            f"{food_item.name} is now available.",
            "success"
        )

    else:

        flash(
            f"{food_item.name} is now unavailable.",
            "success"
        )

    return redirect(
        url_for("admin.food_items")
    )

# ==============================
# ORDER MANAGEMENT
# ==============================

@admin.route("/orders")
@admin_required
def orders():

    all_orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()

    return render_template(
        "admin/orders.html",
        orders=all_orders
    )


# ==============================
# ORDER DETAILS
# ==============================

@admin.route("/orders/<int:order_id>")
@admin_required
def order_details(order_id):

    order = Order.query.get_or_404(order_id)

    return render_template(
        "admin/order_details.html",
        order=order
    )


# ==============================
# UPDATE ORDER STATUS
# ==============================

@admin.route("/orders/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order_status(order_id):

    order = Order.query.get_or_404(order_id)

    new_status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "Confirmed",
        "Preparing",
        "Out for Delivery",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        flash("Invalid order status!", "danger")
        return redirect(
            url_for("admin.order_details", order_id=order.id)
        )

    order.status = new_status
    db.session.commit()

    flash("Order status updated successfully!", "success")

    return redirect(
        url_for("admin.order_details", order_id=order.id)
    )


# ==============================
# UPDATE PAYMENT STATUS
# ==============================

@admin.route("/orders/<int:order_id>/payment", methods=["POST"])
@admin_required
def update_payment_status(order_id):

    order = Order.query.get_or_404(order_id)

    new_payment_status = request.form.get("payment_status")

    allowed_payment_statuses = [
        "Pending",
        "Paid",
        "Failed",
        "Refunded"
    ]

    if new_payment_status not in allowed_payment_statuses:
        flash("Invalid payment status!", "danger")
        return redirect(
            url_for("admin.order_details", order_id=order.id)
        )

    order.payment_status = new_payment_status
    db.session.commit()

    flash("Payment status updated successfully!", "success")

    return redirect(
        url_for("admin.order_details", order_id=order.id)
    )
