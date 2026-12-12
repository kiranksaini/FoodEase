import os
import re
from app import app
from models.models import db, FoodItem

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
    food_items = FoodItem.query.all()

    for food in food_items:
        if food.image:
            continue

        key = normalize(food.name)

        if key in image_map:
            food.image = "images/" + image_map[key]
            updated += 1
        else:
            unmatched.append(food.name)

    db.session.commit()

print("\nImages assigned successfully:", updated)
print("\nUnmatched dishes:")

for name in unmatched:
    print("-", name)

print("\nImage assignment completed!")
