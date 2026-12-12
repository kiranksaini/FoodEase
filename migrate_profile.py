from app import app, db
from sqlalchemy import inspect, text

with app.app_context():

    inspector = inspect(db.engine)

    # Get existing columns from users table
    columns = [
        column["name"]
        for column in inspector.get_columns("users")
    ]

    # Add profile_image only if it doesn't exist
    if "profile_image" not in columns:

        with db.engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE users "
                    "ADD COLUMN profile_image VARCHAR(255)"
                )
            )

        print("Profile image column added successfully!")

    else:
        print("Profile image column already exists!")

print("Migration completed!")