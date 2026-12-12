from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash, jsonify
)

from flask_login import login_required, current_user

from models.models import (
    db, Restaurant, Category, FoodItem,
    Order, OrderItem
)
import os
import uuid
import razorpay

from flask import current_app
from werkzeug.utils import secure_filename

customer = Blueprint("customer", __name__)
def get_razorpay_client():
    key_id = current_app.config.get("RAZORPAY_KEY_ID")
    key_secret = current_app.config.get("RAZORPAY_KEY_SECRET")

    if not key_id or not key_secret:
        raise ValueError("Razorpay API keys are missing.")

    return razorpay.Client(
        auth=(key_id, key_secret)
    )

@customer.route("/explore")
@login_required
def explore():

    categories = Category.query.order_by(Category.name.asc()).all()

    all_restaurants = Restaurant.query.filter_by(
        is_active=True
    ).order_by(Restaurant.name.asc()).all()

    search_query = request.args.get("q", "").strip()

    restaurants = all_restaurants

    def normalize(text):
        if not text:
            return ""

        return "".join(
            character.lower()
            for character in text
            if character.isalnum()
        )

    normalized_search = normalize(search_query)

    if normalized_search:

        matching_restaurant_ids = set()

        active_restaurant_ids = {
            restaurant.id
            for restaurant in all_restaurants
        }

        # Search restaurant names
        for restaurant in all_restaurants:

            restaurant_name = normalize(restaurant.name)

            if normalized_search in restaurant_name:
                matching_restaurant_ids.add(restaurant.id)

        # Search food names
        available_food_items = FoodItem.query.filter_by(
            is_available=True
        ).all()

        for food in available_food_items:

            food_name = normalize(food.name)

            if (
                normalized_search in food_name
                and food.restaurant_id in active_restaurant_ids
            ):
                matching_restaurant_ids.add(food.restaurant_id)

        restaurants = [
            restaurant
            for restaurant in all_restaurants
            if restaurant.id in matching_restaurant_ids
        ]

    result_count = len(restaurants)

    return render_template(
        "explore.html",
        categories=categories,
        restaurants=restaurants,
        search_query=search_query,
        result_count=result_count
    )


# ==========================================
# ALL RESTAURANTS
# ==========================================

@customer.route("/restaurants")
def restaurants():

    all_restaurants = Restaurant.query.filter_by(
        is_active=True
    ).order_by(Restaurant.name.asc()).all()

    return render_template(
        "restaurants.html",
        restaurants=all_restaurants
    )


# ==========================================
# RESTAURANT MENU
# ==========================================

@customer.route("/restaurant/<int:restaurant_id>")
def restaurant_menu(restaurant_id):

    restaurant = Restaurant.query.filter_by(
        id=restaurant_id,
        is_active=True
    ).first_or_404()

    food_items = FoodItem.query.filter_by(
        restaurant_id=restaurant.id,
        is_available=True
    ).order_by(FoodItem.name.asc()).all()

    return render_template(
        "restaurant_menu.html",
        restaurant=restaurant,
        food_items=food_items
    )


# ==========================================
# FOOD CATEGORY
# ==========================================

@customer.route("/category/<int:category_id>")
def category(category_id):

    selected_category = Category.query.get_or_404(category_id)

    food_items = FoodItem.query.filter_by(
        category_id=selected_category.id,
        is_available=True
    ).all()

    food_items = [
        food
        for food in food_items
        if food.restaurant and food.restaurant.is_active
    ]

    return render_template(
        "category.html",
        category=selected_category,
        food_items=food_items
    )
    # ==========================================
# ADD TO CART
# ==========================================

@customer.route("/cart/add/<int:food_id>", methods=["POST"])
@login_required
def add_to_cart(food_id):
    print("\n========== ADD TO CART DEBUG ==========")
    print("Food ID received:", food_id)

    food = FoodItem.query.filter_by(
        id=food_id,
        is_available=True
    ).first()

    if food is None:
        print("ERROR: Food item not found or unavailable")
        flash("Food item not found or unavailable.", "error")
        return redirect(url_for("customer.explore"))

    print("Food name:", food.name)
    print("Food price:", food.price)

    if not food.restaurant or not food.restaurant.is_active:
        print("ERROR: Restaurant is inactive")
        flash("This food item is currently unavailable.", "error")
        return redirect(url_for("customer.explore"))

    cart = session.get("cart", {})
    print("Cart before adding:", cart)

    food_id_string = str(food.id)

    cart[food_id_string] = cart.get(food_id_string, 0) + 1

    session["cart"] = cart
    session.modified = True

    print("Cart after adding:", session["cart"])
    print("=======================================\n")

    flash(f"{food.name} added to your cart!", "success")

    return redirect(url_for("customer.view_cart"))

# ==========================================
# VIEW CART
# ==========================================

@customer.route("/cart")
@login_required
def view_cart():

    cart = session.get("cart", {})

    cart_items = []
    subtotal = 0

    for food_id, quantity in cart.items():

        food = db.session.get(FoodItem, int(food_id))

        # Skip deleted or unavailable food
        if (
            food is None
            or not food.is_available
            or food.restaurant is None
            or not food.restaurant.is_active
        ):
            continue

        quantity = max(1, int(quantity))
        item_total = food.price * quantity

        cart_items.append({
            "food": food,
            "quantity": quantity,
            "item_total": item_total
        })

        subtotal += item_total

    # Remove unavailable items from the session cart
    valid_cart = {
        str(item["food"].id): item["quantity"]
        for item in cart_items
    }

    session["cart"] = valid_cart

    total_items = sum(
        item["quantity"] for item in cart_items
    )

    return render_template(
        "cart.html",
        cart_items=cart_items,
        subtotal=subtotal,
        total_items=total_items
    )


# ==========================================
# UPDATE CART QUANTITY
# ==========================================

@customer.route("/cart/update/<int:food_id>", methods=["POST"])
@login_required
def update_cart(food_id):

    cart = session.get("cart", {})
    food_id_string = str(food_id)

    if food_id_string not in cart:
        flash("This item is not in your cart.", "error")
        return redirect(url_for("customer.view_cart"))

    try:
        quantity = int(request.form.get("quantity", 1))
    except (ValueError, TypeError):
        flash("Please enter a valid quantity.", "error")
        return redirect(url_for("customer.view_cart"))

    if quantity <= 0:
        cart.pop(food_id_string, None)
        flash("Item removed from your cart.", "success")

    elif quantity > 99:
        flash("You can add a maximum of 99 units per item.", "error")
        return redirect(url_for("customer.view_cart"))

    else:
        cart[food_id_string] = quantity
        flash("Cart quantity updated!", "success")

    session["cart"] = cart
    session.modified = True

    return redirect(url_for("customer.view_cart"))


# ==========================================
# REMOVE ITEM FROM CART
# ==========================================

@customer.route("/cart/remove/<int:food_id>", methods=["POST"])
@login_required
def remove_from_cart(food_id):

    cart = session.get("cart", {})
    food_id_string = str(food_id)

    if food_id_string in cart:
        cart.pop(food_id_string)

        session["cart"] = cart
        session.modified = True

        flash("Item removed from your cart.", "success")

    return redirect(url_for("customer.view_cart"))

# ==========================================
# CHECKOUT
# ==========================================

@customer.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():

    cart = session.get("cart", {})

    if not cart:
        flash("Your cart is empty!", "error")
        return redirect(url_for("customer.view_cart"))

    cart_items = []
    subtotal = 0

    for food_id, quantity in cart.items():

        food = db.session.get(FoodItem, int(food_id))

        if (
            food is None
            or not food.is_available
            or food.restaurant is None
            or not food.restaurant.is_active
        ):
            continue

        quantity = int(quantity)

        if quantity < 1 or quantity > 99:
            flash("Invalid cart quantity.", "error")
            return redirect(url_for("customer.view_cart"))

        item_total = food.price * quantity

        cart_items.append({
            "food": food,
            "quantity": quantity,
            "item_total": item_total
        })

        subtotal += item_total

    if not cart_items:
        session["cart"] = {}
        flash("Your cart has no available items.", "error")
        return redirect(url_for("customer.view_cart"))

    if request.method == "POST":

        customer_name = request.form.get(
            "customer_name", ""
        ).strip()

        customer_email = request.form.get(
            "customer_email", ""
        ).strip()

        phone = request.form.get(
            "phone", ""
        ).strip()

        delivery_address = request.form.get(
            "delivery_address", ""
        ).strip()

        payment_method = request.form.get(
            "payment_method", ""
        ).strip()

        if not all([
            customer_name,
            customer_email,
            phone,
            delivery_address
        ]):
            flash("Please complete all delivery details.", "error")

        elif len(phone) < 10 or len(phone) > 15:
            flash("Please enter a valid phone number.", "error")

        elif payment_method not in [
            "Cash on Delivery",
            "Online Payment"
        ]:
            flash("Please select a valid payment method.", "error")

        else:

            try:

                # ONLINE PAYMENT
                if payment_method == "Online Payment":

                    client = get_razorpay_client()

                    amount_in_paise = int(
                        round(subtotal * 100)
                    )

                    razorpay_order = client.order.create(
                        data={
                            "amount": amount_in_paise,
                            "currency": "INR",
                            "receipt": (
                                f"foodease_{current_user.id}_"
                                f"{uuid.uuid4().hex[:16]}"
                            )
                        }
                    )

                    new_order = Order(
                        user_id=current_user.id,
                        customer_name=customer_name,
                        customer_email=customer_email,
                        phone=phone,
                        delivery_address=delivery_address,
                        total_amount=subtotal,
                        payment_method="Online Payment",
                        payment_status="Pending",
                        status="Pending",
                        razorpay_order_id=razorpay_order["id"]
                    )

                    db.session.add(new_order)
                    db.session.flush()

                    for item in cart_items:

                        order_item = OrderItem(
                            order_id=new_order.id,
                            food_id=item["food"].id,
                            quantity=item["quantity"],
                            price=item["food"].price,
                            subtotal=item["item_total"]
                        )

                        db.session.add(order_item)

                    current_user.saved_address = delivery_address

                    db.session.commit()

                    # Keep cart until payment is verified.
                    return redirect(
                        url_for(
                            "customer.pay_order",
                            order_id=new_order.id
                        )
                    )

                # CASH ON DELIVERY
                else:

                    new_order = Order(
                        user_id=current_user.id,
                        customer_name=customer_name,
                        customer_email=customer_email,
                        phone=phone,
                        delivery_address=delivery_address,
                        total_amount=subtotal,
                        payment_method="Cash on Delivery",
                        status="Pending",
                        payment_status="Pending"
                    )

                    db.session.add(new_order)
                    db.session.flush()

                    for item in cart_items:

                        order_item = OrderItem(
                            order_id=new_order.id,
                            food_id=item["food"].id,
                            quantity=item["quantity"],
                            price=item["food"].price,
                            subtotal=item["item_total"]
                        )

                        db.session.add(order_item)

                    current_user.saved_address = delivery_address

                    db.session.commit()

                    session["cart"] = {}
                    session.modified = True

                    flash(
                        "Your order has been placed successfully!",
                        "success"
                    )

                    return redirect(
                        url_for(
                            "customer.order_confirmation",
                            order_id=new_order.id
                        )
                    )

            except Exception as e:

                db.session.rollback()

                print("ORDER PLACEMENT ERROR:", e)

                flash(
                    "Something went wrong while placing your order.",
                    "error"
                )

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        subtotal=subtotal,
        customer=current_user
    )

# ==========================================
# RAZORPAY PAYMENT PAGE
# ==========================================

@customer.route("/pay/<int:order_id>")
@login_required
def pay_order(order_id):

    order = Order.query.filter_by(
        id=order_id,
        user_id=current_user.id,
        payment_method="Online Payment"
    ).first_or_404()

    if order.payment_status == "Paid":
        return redirect(
            url_for(
                "customer.order_confirmation",
                order_id=order.id
            )
        )

    if not order.razorpay_order_id:
        flash("Invalid payment order.", "error")
        return redirect(url_for("customer.view_cart"))

    return render_template(
        "pay.html",
        order=order,
        razorpay_key_id=current_app.config.get(
            "RAZORPAY_KEY_ID"
        ),
        amount_in_paise=int(round(order.total_amount * 100))
    )


# ==========================================
# VERIFY RAZORPAY PAYMENT
# ==========================================

@customer.route(
    "/verify-payment/<int:order_id>",
    methods=["POST"]
)
@login_required
def verify_payment(order_id):

    order = Order.query.filter_by(
        id=order_id,
        user_id=current_user.id,
        payment_method="Online Payment"
    ).first_or_404()

    if order.payment_status == "Paid":
        return jsonify({
            "success": True,
            "redirect_url": url_for(
                "customer.order_confirmation",
                order_id=order.id
            )
        })

    data = request.get_json(silent=True) or {}

    payment_id = data.get("razorpay_payment_id")
    submitted_order_id = data.get("razorpay_order_id")
    signature = data.get("razorpay_signature")

    if not all([payment_id, submitted_order_id, signature]):
        return jsonify({
            "success": False,
            "message": "Payment details are incomplete."
        }), 400

    # Always compare with the order ID stored on our server.
    if submitted_order_id != order.razorpay_order_id:
        return jsonify({
            "success": False,
            "message": "Payment order ID does not match."
        }), 400

    try:

        client = get_razorpay_client()

        # Verify payment signature using Razorpay SDK.
        client.utility.verify_payment_signature({
            "razorpay_order_id": order.razorpay_order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature
        })

        # Fetch payment details directly from Razorpay.
        payment = client.payment.fetch(payment_id)

        expected_amount = int(
            round(order.total_amount * 100)
        )

        if (
            payment.get("order_id") != order.razorpay_order_id
            or payment.get("amount") != expected_amount
            or payment.get("currency") != "INR"
        ):
            return jsonify({
                "success": False,
                "message": "Payment details do not match the order."
            }), 400

        # Only captured payments are marked as Paid.
        if payment.get("status") != "captured":
            return jsonify({
                "success": False,
                "message": (
                    "Payment is not captured yet. "
                    "Please try again shortly."
                )
            }), 400

        order.razorpay_payment_id = payment_id
        order.payment_status = "Paid"

        db.session.commit()

        # Clear cart only after successful verification.
        session["cart"] = {}
        session.modified = True

        return jsonify({
            "success": True,
            "redirect_url": url_for(
                "customer.order_confirmation",
                order_id=order.id
            )
        })

    except Exception as e:

        db.session.rollback()

        print("RAZORPAY VERIFICATION ERROR:", e)

        return jsonify({
            "success": False,
            "message": "Payment verification failed. Please contact support if money was deducted."
        }), 400
    
# ==========================================
# ORDER CONFIRMATION
# ==========================================

@customer.route("/order-confirmation/<int:order_id>")
@login_required
def order_confirmation(order_id):

    order = Order.query.filter_by(
        id=order_id,
        user_id=current_user.id
    ).first_or_404()

    return render_template(
        "order_confirmation.html",
        order=order
    )
    
 # ==========================================
# MY ORDERS
# ==========================================

@customer.route("/my-orders")
@login_required
def my_orders():

    orders = Order.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Order.created_at.desc()
    ).all()

    orders_data = []

    for order in orders:

        items_data = []

        for item in order.items:

            food = db.session.get(FoodItem, item.food_id)

            items_data.append({
                "name": food.name if food else "Food item unavailable",
                "quantity": item.quantity,
                "price": item.price,
                "subtotal": item.subtotal
            })

        # IMPORTANT: Append each order only ONCE,
        # after collecting all its food items.

        orders_data.append({
            "order": order,
            "items_list": items_data
        })

    return render_template(
        "my_orders.html",
        orders_data=orders_data
    )
    
    # ==========================================
# EDIT CUSTOMER PROFILE
# ==========================================

@customer.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        saved_address = request.form.get(
            "saved_address", ""
        ).strip()

        # Validate customer name
        if not name:
            flash("Name cannot be empty.", "error")
            return redirect(url_for("customer.edit_profile"))

        if len(name) > 100:
            flash("Name cannot exceed 100 characters.", "error")
            return redirect(url_for("customer.edit_profile"))

        try:
            current_user.name = name
            current_user.saved_address = saved_address

            db.session.commit()

            flash(
                "Your profile has been updated successfully!",
                "success"
            )

            return redirect(url_for("customer.profile"))

        except Exception as e:

            db.session.rollback()

            print("PROFILE UPDATE ERROR:", e)

            flash(
                "Unable to update your profile. Please try again.",
                "error"
            )

    return render_template(
        "edit_profile.html",
        customer=current_user
    )
    
 # ==========================================
# CUSTOMER PROFILE
# ==========================================

@customer.route("/profile")
@login_required
def profile():

    total_orders = Order.query.filter_by(
        user_id=current_user.id
    ).count()

    pending_orders = Order.query.filter_by(
        user_id=current_user.id,
        status="Pending"
    ).count()

    completed_orders = Order.query.filter_by(
        user_id=current_user.id,
        status="Completed"
    ).count()

    recent_orders = Order.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Order.created_at.desc()
    ).limit(3).all()

    return render_template(
        "profile.html",
        customer=current_user,
        total_orders=total_orders,
        pending_orders=pending_orders,
        completed_orders=completed_orders,
        recent_orders=recent_orders
    )

# ==========================================
# PROFILE PICTURE UPLOAD
# ==========================================

@customer.route("/profile/upload-picture", methods=["POST"])
@login_required
def upload_profile_picture():

    file = request.files.get("profile_image")

    # Check whether a file was selected
    if not file or not file.filename:
        flash("Please select an image first.", "error")
        return redirect(url_for("customer.profile"))

    # Allowed image extensions
    allowed_extensions = {"jpg", "jpeg", "png", "webp"}

    original_name = secure_filename(file.filename)

    if "." not in original_name:
        flash("Invalid image file.", "error")
        return redirect(url_for("customer.profile"))

    extension = original_name.rsplit(".", 1)[1].lower()

    if extension not in allowed_extensions:
        flash("Only JPG, JPEG, PNG and WEBP images are allowed.", "error")
        return redirect(url_for("customer.profile"))

    # Check file size (maximum 2 MB)
    file.stream.seek(0, os.SEEK_END)
    file_size = file.stream.tell()
    file.stream.seek(0)

    if file_size > 2 * 1024 * 1024:
        flash("Image size must not exceed 2 MB.", "error")
        return redirect(url_for("customer.profile"))

    # Verify actual image format using file signatures
    header = file.stream.read(12)
    file.stream.seek(0)

    valid_image = (
        (extension in {"jpg", "jpeg"} and header.startswith(b"\xff\xd8\xff"))
        or (extension == "png" and header.startswith(b"\x89PNG\r\n\x1a\n"))
        or (
            extension == "webp"
            and header.startswith(b"RIFF")
            and header[8:12] == b"WEBP"
        )
    )

    if not valid_image:
        flash("The selected file is not a valid image.", "error")
        return redirect(url_for("customer.profile"))

    # Create upload folder
    upload_folder = os.path.join(
        current_app.root_path,
        "static",
        "uploads",
        "profile_pictures"
    )

    os.makedirs(upload_folder, exist_ok=True)

    # Generate a unique filename
    new_filename = f"{uuid.uuid4().hex}.{extension}"

    file_path = os.path.join(upload_folder, new_filename)

    try:
        # Save new image
        file.save(file_path)

        old_image = current_user.profile_image

        # Update database
        current_user.profile_image = new_filename
        db.session.commit()

        # Delete previous image after successful database update
        if old_image:
            old_path = os.path.join(
                upload_folder,
                os.path.basename(old_image)
            )

            if os.path.isfile(old_path):
                os.remove(old_path)

        flash("Profile picture updated successfully!", "success")

    except Exception as e:
        db.session.rollback()

        if os.path.isfile(file_path):
            os.remove(file_path)

        print("PROFILE IMAGE UPLOAD ERROR:", e)

        flash("Unable to upload profile picture. Please try again.", "error")

    return redirect(url_for("customer.profile"))