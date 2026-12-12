import os
import re
from app import app
from models.models import db, Restaurant

image_folder = os.path.join("static", "images")

def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())

image_files = [
    f for f in os.listdir(image_folder)
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
]

image_map = {
    normalize(os.path.splitext(filename)[0]): filename
    for filename in image_files
}

updated = 0
unmatched = []

with app.app_context():

    restaurants = Restaurant.query.all()

    for restaurant in restaurants:

        if restaurant.image:
            continue

        key = normalize(restaurant.name)

        if key in image_map:
            restaurant.image = "images/" + image_map[key]
            updated += 1
        else:
            unmatched.append(restaurant.name)

    db.session.commit()

print("\nRestaurant images assigned:", updated)

print("\nRestaurants without matching images:")

for name in unmatched:
    print("-", name)

print("\nRestaurant image assignment completed!")
