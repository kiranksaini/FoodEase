# 🍔 FoodEase – Full-Stack Food Ordering System

**FoodEase** is a web-based food ordering application developed using Python Flask, SQLite, HTML, CSS, and JavaScript. It provides customers with a convenient platform to explore restaurants, browse food items, manage shopping carts, place orders, and make payments online or through Cash on Delivery.

The application also includes an administrative dashboard that allows administrators to manage users, restaurants, food categories, food items, and customer orders.

---

## 📌 Project Overview

FoodEase aims to simplify the food ordering process by providing an integrated platform for customers and administrators.

The system follows a client-server architecture and uses Flask for backend processing, SQLite for database management, and responsive frontend technologies for the user interface.

## ✨ Key Features

### 👤 Customer Module

- Customer registration and login.
- Email verification.
- Browse available restaurants.
- Explore food categories and menus.
- View food details and prices.
- Add food items to the shopping cart.
- Update item quantities and remove items.
- Place food orders.
- Save and manage delivery addresses.
- Cash on Delivery (COD).
- Online payment integration using Razorpay.
- View previous orders and order statuses.
- Manage customer profiles and profile pictures.

### 🛠️ Admin Module

- Secure administrator login.
- Admin dashboard with project statistics.
- View and manage registered users.
- Add, edit, and manage restaurants.
- Create and manage food categories.
- Add, update, and manage food items.
- Manage customer orders.
- Update order statuses.
- Protect historical order records from accidental food-item deletion.

### 💳 Payment Management

- Cash on Delivery.
- Razorpay online payment integration.
- Payment verification.
- Payment status management.

**Note:** Razorpay integration was developed and tested using the test environment.

---

## 🧰 Technologies Used

| Technology         | Purpose                                    |
| ------------------ | ------------------------------------------ |
| Python             | Backend programming                        |
| Flask              | Web application framework                  |
| HTML5              | Webpage structure                          |
| CSS3               | Styling and layout                         |
| JavaScript         | Frontend interactivity                     |
| SQLite             | Database management                        |
| Flask-SQLAlchemy   | Database ORM                               |
| Flask-Login        | User authentication and session management |
| Flask-Mail         | Email verification                         |
| Jinja2             | Dynamic HTML templates                     |
| Razorpay           | Online payment integration                 |
| Visual Studio Code | Development environment                    |

---

## 🏗️ Project Structure

```text
Food Ordering System/
│
├── app.py
├── config.py
├── extensions.py
├── requirements.txt
│
├── models/
│   └── models.py
│
├── routes/
│   ├── admin.py
│   ├── auth.py
│   ├── customer.py
│   ├── delivery.py
│   └── restaurant.py
│
├── database/
│   └── food_ordering.db
│
├── static/
│   ├── css/
│   │   ├── style.css
│   │   └── admin.css
│   ├── js/
│   │   └── main.js
│   ├── images/
│   └── uploads/
│
├── templates/
│   ├── admin/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── restaurants.html
│   ├── restaurant_menu.html
│   ├── category.html
│   ├── cart.html
│   ├── checkout.html
│   ├── my_orders.html
│   └── profile.html
│
└── README.md
```

_The structure above is a simplified representation of the project._

---

## ⚙️ Installation and Setup

Follow these steps to run FoodEase on your local computer.

### 1. Clone the Repository

```bash
git clone https://github.com/kiranksaini/FoodEase.git
```

### 2. Open the Project Folder

```bash
cd FoodEase
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
venv\Scripts\Activate
```

### 5. Install Required Packages

```bash
pip install -r requirements.txt
```

### 6. Configure the Application

Configure the required application settings, email credentials, Flask secret key, and Razorpay credentials according to `config.py`.

Keep private credentials in environment variables or a local `.env` file. Never publish passwords, secret keys, or payment credentials.

### 7. Initialize the Database

The local SQLite database is not included in the repository. Initialize the database using the project's database setup or initialization process before running the application.

### 8. Run the Application

```bash
python app.py
```

### 9. Open in Your Browser

```text
http://127.0.0.1:5000
```

---

## 🖼️ Screenshots

Screenshots of the application can be added here to demonstrate its user interface and functionality.

### Customer Interface

- Home Page
- Registration and Login
- Restaurant Listing
- Food Categories
- Restaurant Menu
- Shopping Cart
- Checkout Page
- Payment Interface
- My Orders
- Customer Profile

### Admin Interface

- Admin Dashboard
- User Management
- Restaurant Management
- Category Management
- Food Item Management
- Order Management

---

## 🔄 Order Status

FoodEase supports the following order statuses:

- Pending
- Confirmed
- Preparing
- Out for Delivery
- Delivered
- Cancelled

---

## 🔐 Security Features

- Password-based authentication.
- Email verification.
- Role-based access control.
- Protected administrator routes.
- Session management.
- Payment verification.
- Environment-based configuration for sensitive credentials.

---

## 🚀 Future Enhancements

The project can be extended with the following features:

- Live order tracking.
- Dedicated delivery partner module.
- Mobile application.
- Customer reviews and ratings.
- Push notifications.
- AI-based food recommendations.
- Advanced search and filtering.
- Discount coupons and promotional offers.
- Cloud deployment.

---

## 🎯 Project Objective

The primary objective of FoodEase is to develop a user-friendly and efficient online food ordering platform that simplifies restaurant browsing, food selection, order placement, and payment processing while providing administrators with an organized management system.

---

## 👩‍💻 Developer

**Kiranjit Kaur**

Master of Computer Applications (MCA)  
Rayat Bahra Professional University, Hoshiarpur, Punjab

**Academic Session:** 2025–2027

---

## 📂 GitHub Repository

[FoodEase – Full-Stack Food Ordering System](https://github.com/kiranksaini/FoodEase)

---

## 📜 License

This project was developed for academic purposes as part of the Master of Computer Applications programme.
