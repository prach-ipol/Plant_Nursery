import os
from datetime import datetime
from urllib.parse import quote_plus, urlparse

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from pymongo import MongoClient
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "nursery-secret-key")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
mongo_client = MongoClient(MONGO_URI)
db_name = os.getenv("MONGO_DB_NAME")
if not db_name:
    parsed_uri = urlparse(MONGO_URI)
    db_name = parsed_uri.path.replace("/", "") or "plant_nursery"
db = mongo_client[db_name]

user_registration_col = db["user_registration"]
user_login_col = db["user_login"]
orders_col = db["order"]

ADMIN_USER = "admin"
ADMIN_PASSWORD = "Nursery@2026"

PLANTS = [
    {"id": "mango-tree", "name": "Mango Tree", "desc": "Juicy home-grown mangoes with warm, sunny care.", "price": 799},
    {"id": "guava-plant", "name": "Guava Plant", "desc": "Sweet, aromatic guavas. Great for backyard gardens.", "price": 349},
    {"id": "banana-sapling", "name": "Banana Sapling", "desc": "Fast-growing plant for delicious home harvests.", "price": 249},
    {"id": "coconut-palm", "name": "Coconut Palm", "desc": "Tropical vibe with fresh coconuts (with proper sunlight).", "price": 999},
    {"id": "papaya-plant", "name": "Papaya Plant", "desc": "Quick fruiting and easy maintenance in sunny spots.", "price": 399},
    {"id": "jackfruit-sapling", "name": "Jackfruit Sapling", "desc": "Big, flavorful jackfruits for a long-term garden favorite.", "price": 899},
    {"id": "pomegranate", "name": "Pomegranate", "desc": "Beautiful blooms and sweet, ruby-red fruit.", "price": 549},
    {"id": "lemon-plant", "name": "Lemon Plant", "desc": "Zesty lemons for home cooking and fresh fragrance.", "price": 299},
    {"id": "orange-plant", "name": "Orange Plant", "desc": "Sun-loving citrus with bright, juicy harvests.", "price": 499},
    {"id": "custard-apple", "name": "Custard Apple", "desc": "Creamy, custard-like fruit with warm weather benefits.", "price": 599},
    {"id": "sapota", "name": "Sapota (Chikoo)", "desc": "Soft, sweet sapota fruit - ideal for Indian summers.", "price": 449},
    {"id": "guava-red", "name": "Guava (Red Variety)", "desc": "Different flavor profile with tangy sweetness.", "price": 379},
    {"id": "amla-plant", "name": "Amla Plant", "desc": "Tangy, antioxidant-rich Indian gooseberry for daily wellness.", "price": 329},
    {"id": "jamun-tree", "name": "Jamun Tree", "desc": "Sweet purple jamuns that taste like summer in India.", "price": 549},
    {"id": "bael-tree", "name": "Bael Tree", "desc": "Wood apple with sweet pulp, perfect for refreshing drinks.", "price": 599},
    {"id": "litchi-tree", "name": "Litchi Tree", "desc": "Fragrant litchis with juicy texture and a sweet aroma.", "price": 749},
    {"id": "star-fruit", "name": "Star Fruit Plant", "desc": "Crunchy, star-shaped fruit with a tropical zesty flavor.", "price": 399},
    {"id": "mulberry-tree", "name": "Mulberry Tree", "desc": "Juicy mulberries for healthy snacks, desserts, and jams.", "price": 299},
    {"id": "indian-fig", "name": "Indian Fig (Anjeer)", "desc": "Sweet figs (anjeer) grown fresh for a wholesome everyday treat.", "price": 499},
    {"id": "watermelon-vine", "name": "Watermelon Vine", "desc": "Cool, juicy summer watermelon with a healthy homegrown taste.", "price": 199},
    {"id": "pineapple-plant", "name": "Pineapple Plant", "desc": "Sweet and fragrant pineapple - grow your own tropical delight.", "price": 399},
    {"id": "dragon-fruit", "name": "Dragon Fruit Plant", "desc": "Bright pink fruit with a mild sweetness and crisp texture.", "price": 649},
    {"id": "date-palm", "name": "Date Palm Sapling", "desc": "Homegrown dates on a healthy palm - slow, steady growth.", "price": 799},
    {"id": "kokum-tree", "name": "Kokum Tree", "desc": "Konkan kokum fruit for sharbat, flavoring, and summer coolers.", "price": 549},
]


IMAGE_URLS = {
    "mango-tree": "https://images.pexels.com/photos/5353806/pexels-photo-5353806.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "guava-plant": "https://images.pexels.com/photos/5353807/pexels-photo-5353807.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "banana-sapling": "https://images.pexels.com/photos/8726276/pexels-photo-8726276.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "coconut-palm": "https://images.pexels.com/photos/9747/coconut-palms-tree-palm-9747.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "papaya-plant": "https://images.pexels.com/photos/3722622/pexels-photo-3722622.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "jackfruit-sapling": "https://images.pexels.com/photos/8726276/pexels-photo-8726276.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "pomegranate": "https://images.pexels.com/photos/1389366/pexels-photo-1389366.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "lemon-plant": "https://images.pexels.com/photos/4957040/pexels-photo-4957040.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "orange-plant": "https://images.pexels.com/photos/2828010/pexels-photo-2828010.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "custard-apple": "https://images.pexels.com/photos/1390235/pexels-photo-1390235.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "sapota": "https://images.pexels.com/photos/3555615/pexels-photo-3555615.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "guava-red": "https://images.pexels.com/photos/5353807/pexels-photo-5353807.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "amla-plant": "https://images.pexels.com/photos/4957040/pexels-photo-4957040.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "jamun-tree": "https://images.pexels.com/photos/4956547/pexels-photo-4956547.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "bael-tree": "https://images.pexels.com/photos/4957028/pexels-photo-4957028.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "litchi-tree": "https://images.pexels.com/photos/2829220/pexels-photo-2829220.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "star-fruit": "https://images.pexels.com/photos/4956547/pexels-photo-4956547.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "mulberry-tree": "https://images.pexels.com/photos/8726276/pexels-photo-8726276.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "indian-fig": "https://images.pexels.com/photos/3722622/pexels-photo-3722622.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "watermelon-vine": "https://images.pexels.com/photos/4965690/pexels-photo-4965690.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "pineapple-plant": "https://images.pexels.com/photos/3018556/pexels-photo-3018556.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "dragon-fruit": "https://images.pexels.com/photos/1268101/pexels-photo-1268101.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "date-palm": "https://images.pexels.com/photos/2004161/pexels-photo-2004161.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
    "kokum-tree": "https://images.pexels.com/photos/8726276/pexels-photo-8726276.jpeg?auto=compress&cs=tinysrgb&w=400&h=300&fit=crop",
}


IMAGE_SEARCH_TERMS = {
    "mango-tree": "mango plant",
    "guava-plant": "guava plant",
    "banana-sapling": "banana plant",
    "coconut-palm": "coconut palm plant",
    "papaya-plant": "papaya plant",
    "jackfruit-sapling": "jackfruit plant",
    "pomegranate": "pomegranate plant",
    "lemon-plant": "lemon plant",
    "orange-plant": "orange plant",
    "custard-apple": "custard apple plant",
    "sapota": "sapota plant",
    "guava-red": "red guava plant",
    "amla-plant": "amla plant",
    "jamun-tree": "jamun plant",
    "bael-tree": "bael plant",
    "litchi-tree": "litchi plant",
    "star-fruit": "star fruit plant",
    "mulberry-tree": "mulberry plant",
    "indian-fig": "fig plant",
    "watermelon-vine": "watermelon vine plant",
    "pineapple-plant": "pineapple plant",
    "dragon-fruit": "dragon fruit plant",
    "date-palm": "date palm plant",
    "kokum-tree": "kokum plant",
}


@app.route("/plant-image/<plant_id>")
def plant_image(plant_id):
    """Generate a simple plant icon/image for the given plant ID"""
    colors = {
        "mango-tree": "#8B4513",
        "guava-plant": "#228B22",
        "banana-sapling": "#FFD700",
        "coconut-palm": "#DAA520",
        "papaya-plant": "#FF6347",
        "jackfruit-sapling": "#FF8C00",
        "pomegranate": "#DC143C",
        "lemon-plant": "#FFFF00",
        "orange-plant": "#FFA500",
        "custard-apple": "#9370DB",
        "sapota": "#CD853F",
        "guava-red": "#FF4500",
        "amla-plant": "#90EE90",
        "jamun-tree": "#4B0082",
        "bael-tree": "#6B8E23",
        "litchi-tree": "#FF69B4",
        "star-fruit": "#FFD700",
        "mulberry-tree": "#8B008B",
        "indian-fig": "#228B22",
        "watermelon-vine": "#FF6347",
        "pineapple-plant": "#FFD700",
        "dragon-fruit": "#FF1493",
        "date-palm": "#D2B48C",
        "kokum-tree": "#8B4513",
    }
    
    color = colors.get(plant_id, "#2F7A5F")
    plant_name = plant_id.replace("-", " ").title()
    
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
      <rect width="400" height="300" fill="#f0f7f3"/>
      <circle cx="200" cy="180" r="60" fill="{color}"/>
      <rect x="190" y="180" width="20" height="80" fill="#8B4513"/>
      <ellipse cx="160" cy="120" rx="30" ry="50" fill="{color}" opacity="0.8"/>
      <ellipse cx="240" cy="120" rx="30" ry="50" fill="{color}" opacity="0.8"/>
      <ellipse cx="200" cy="100" rx="35" ry="55" fill="{color}"/>
      <text x="200" y="280" text-anchor="middle" font-size="20" font-weight="bold" fill="#2F7A5F">{plant_name}</text>
    </svg>'''
    
    from flask import Response
    return Response(svg, mimetype="image/svg+xml")


def get_image_url(plant_id):
    if plant_id in IMAGE_URLS:
        return IMAGE_URLS[plant_id]
    # Fallback to local SVG plant icon
    return url_for("plant_image", plant_id=plant_id)


def enrich_plant_with_image(plant):
    plant_with_image = plant.copy()
    plant_with_image["image_url"] = get_image_url(plant["id"])
    return plant_with_image


def get_plants_with_images(plants):
    return [enrich_plant_with_image(plant) for plant in plants]


def get_plant(plant_id):
    for plant in PLANTS:
        if plant["id"] == plant_id:
            return plant
    return None


def login_required():
    return "username" in session


@app.route("/")
def home():
    featured_plants = get_plants_with_images(PLANTS[:12])
    more_plants = get_plants_with_images(PLANTS[12:])
    return render_template(
        "index.html",
        featured_plants=featured_plants,
        more_plants=more_plants,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        username = request.form.get("username", "").strip().lower()
        contact = request.form.get("contact", "").strip()
        email = request.form.get("email", "").strip().lower()
        city = request.form.get("city", "").strip()
        taluka = request.form.get("taluka", "").strip()
        district = request.form.get("district", "").strip()
        password = request.form.get("password", "")

        if not all([name, username, contact, email, city, taluka, district, password]):
            flash("Please fill all registration fields.")
            return redirect(url_for("register"))

        if user_registration_col.find_one({"username": username}):
            flash("Username already registered. Please login.")
            return redirect(url_for("login"))

        password_hash = generate_password_hash(password)
        user_doc = {
            "name": name,
            "username": username,
            "contact": contact,
            "email": email,
            "city": city,
            "taluka": taluka,
            "district": district,
            "password_hash": password_hash,
            "created_at": datetime.utcnow(),
        }
        user_registration_col.insert_one(user_doc)
        user_login_col.insert_one(
            {
                "username": username,
                "password_hash": password_hash,
                "created_at": datetime.utcnow(),
            }
        )
        flash("Registration successful. Please login.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    next_url = request.args.get("next") or request.form.get("next") or url_for("home")
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        login_user = user_login_col.find_one({"username": username})
        if not login_user:
            flash("You are not registered yet. Please register first.")
            return redirect(url_for("register"))

        if not check_password_hash(login_user["password_hash"], password):
            flash("Invalid username or password.")
            return redirect(url_for("login", next=next_url))

        session["username"] = username
        flash("Login successful.")
        return redirect(next_url)

    return render_template("login.html", next_url=next_url)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home"))


@app.route("/cart/<plant_id>", methods=["GET", "POST"])
def cart(plant_id):
    if not login_required():
        flash("Please login/register to add plants to cart.")
        return redirect(url_for("login", next=url_for("cart", plant_id=plant_id)))

    plant = get_plant(plant_id)
    if not plant:
        flash("Selected plant not found.")
        return redirect(url_for("home"))

    plant = enrich_plant_with_image(plant)
    user = user_registration_col.find_one({"username": session["username"]})
    if not user:
        session.clear()
        flash("Please register before placing orders.")
        return redirect(url_for("register"))

    if request.method == "POST":
        quantity_str = request.form.get("quantity", "1").strip()
        address = request.form.get("address", "").strip()

        if not quantity_str.isdigit() or int(quantity_str) < 1:
            flash("Quantity must be a positive number.")
            return redirect(url_for("cart", plant_id=plant_id))

        quantity = int(quantity_str)
        if not address:
            flash("Address is required.")
            return redirect(url_for("cart", plant_id=plant_id))

        total_price = quantity * plant["price"]
        orders_col.insert_one(
            {
                "username": user["username"],
                "customer_name": user["name"],
                "contact": user["contact"],
                "email": user["email"],
                "plant_id": plant["id"],
                "plant_name": plant["name"],
                "unit_price": plant["price"],
                "quantity": quantity,
                "total_price": total_price,
                "address": address,
                "status": "confirmed",
                "created_at": datetime.utcnow(),
            }
        )
        flash("Order confirmed successfully.")
        return redirect(url_for("orders"))

    return render_template("cart.html", plant=plant, user=user)


@app.route("/orders")
def orders():
    if not login_required():
        flash("Please login to view your orders.")
        return redirect(url_for("login", next=url_for("orders")))

    user_orders = list(
        orders_col.find({"username": session["username"]}).sort("created_at", -1)
    )
    return render_template("orders.html", orders=user_orders)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == ADMIN_USER and password == ADMIN_PASSWORD:
            session["is_admin"] = True
            flash("Admin login successful.")
            return redirect(url_for("admin_dashboard"))
        flash("Invalid admin credentials.")
        return redirect(url_for("admin_login"))

    return render_template("admin_login.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("is_admin"):
        flash("Please login as admin.")
        return redirect(url_for("admin_login"))

    total_plants = len(PLANTS)
    total_users = user_registration_col.count_documents({})
    total_orders = orders_col.count_documents({})

    sold_agg = list(
        orders_col.aggregate([{"$group": {"_id": None, "qty": {"$sum": "$quantity"}}}])
    )
    total_sold = sold_agg[0]["qty"] if sold_agg else 0

    recent_orders = list(orders_col.find({}).sort("created_at", -1).limit(15))

    return render_template(
        "admin_dashboard.html",
        total_plants=total_plants,
        total_sold=total_sold,
        total_users=total_users,
        total_orders=total_orders,
        recent_orders=recent_orders,
    )


@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    flash("Admin logged out.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
