
import os
from decimal import Decimal

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from flask_sqlalchemy import SQLAlchemy

from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


db = SQLAlchemy()
login_manager = LoginManager()


# -----------------------------------
# DATABASE MODELS
# -----------------------------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    image_url = db.Column(db.String(500), default="")
    category = db.Column(db.String(80), default="General")
    stock = db.Column(db.Integer, default=10)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(30), default="PLACED")
    items_json = db.Column(db.Text, nullable=False)


# -----------------------------------
# LOGIN MANAGER
# -----------------------------------

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# -----------------------------------
# APPLICATION FACTORY
# -----------------------------------

def create_app():

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "dev-only-change-this-secret"
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "sqlite:///flaskkart.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager.init_app(app)

    login_manager.login_view = "login"


    # -----------------------------------
    # CART COUNT
    # -----------------------------------

    @app.context_processor
    def cart_count():

        cart = session.get("cart", {})

        return {
            "cart_count": sum(int(q) for q in cart.values())
        }


    # -----------------------------------
    # HOME PAGE
    # -----------------------------------

    @app.route("/")
    def index():

        q = request.args.get("q", "").strip()

        query = Product.query

        if q:
            query = query.filter(
                Product.name.ilike(f"%{q}%")
            )

        products = query.order_by(
            Product.id.desc()
        ).all()

        return render_template(
            "index.html",
            products=products,
            q=q
        )


    # -----------------------------------
    # PRODUCT DETAILS
    # -----------------------------------

    @app.route("/product/<int:product_id>")
    def product_detail(product_id):

        product = Product.query.get_or_404(product_id)

        return render_template(
            "product.html",
            product=product
        )


    # -----------------------------------
    # ADD TO CART
    # -----------------------------------

    @app.post("/cart/add/<int:product_id>")
    def add_to_cart(product_id):

        product = Product.query.get_or_404(product_id)

        cart = session.get("cart", {})

        key = str(product.id)

        cart[key] = min(
            int(cart.get(key, 0)) + 1,
            product.stock
        )

        session["cart"] = cart

        flash(
            f"{product.name} added to cart.",
            "success"
        )

        return redirect(
            request.referrer or url_for("index")
        )


    # -----------------------------------
    # VIEW CART
    # -----------------------------------

    @app.route("/cart")
    def cart():

        cart_data = session.get("cart", {})

        items = []

        total = Decimal("0.00")

        for product_id, quantity in cart_data.items():

            product = db.session.get(
                Product,
                int(product_id)
            )

            if product:

                subtotal = product.price * int(quantity)

                total += subtotal

                items.append({
                    "product": product,
                    "quantity": int(quantity),
                    "subtotal": subtotal
                })

        return render_template(
            "cart.html",
            items=items,
            total=total
        )


    # -----------------------------------
    # UPDATE CART
    # -----------------------------------

    @app.post("/cart/update/<int:product_id>")
    def update_cart(product_id):

        quantity = int(
            request.form.get("quantity", 1)
        )

        product = Product.query.get_or_404(product_id)

        cart = session.get("cart", {})

        if quantity <= 0:

            cart.pop(str(product_id), None)

        else:

            cart[str(product_id)] = min(
                quantity,
                product.stock
            )

        session["cart"] = cart

        return redirect(url_for("cart"))


    # -----------------------------------
    # USER REGISTRATION
    # -----------------------------------

    @app.route("/register", methods=["GET", "POST"])
    def register():

        if request.method == "POST":

            name = request.form.get(
                "name", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip().lower()

            password = request.form.get(
                "password", ""
            )

            if not name or not email or len(password) < 8:

                flash(
                    "Enter your name, a valid email and a password of at least 8 characters.",
                    "danger"
                )

            elif User.query.filter_by(email=email).first():

                flash(
                    "An account with that email already exists.",
                    "danger"
                )

            else:

                user = User(
                    name=name,
                    email=email,
                    password_hash=generate_password_hash(password)
                )

                db.session.add(user)

                db.session.commit()

                login_user(user)

                return redirect(url_for("index"))

        return render_template("register.html")


    # -----------------------------------
    # USER LOGIN
    # -----------------------------------

    @app.route("/login", methods=["GET", "POST"])
    def login():

        if request.method == "POST":

            email = request.form.get(
                "email", ""
            ).strip().lower()

            user = User.query.filter_by(
                email=email
            ).first()

            if user and check_password_hash(
                user.password_hash,
                request.form.get("password", "")
            ):

                login_user(user)

                return redirect(url_for("index"))

            flash(
                "Invalid email or password.",
                "danger"
            )

        return render_template("login.html")


    # -----------------------------------
    # USER LOGOUT
    # -----------------------------------

    @app.get("/logout")
    @login_required
    def logout():

        logout_user()

        return redirect(url_for("index"))


    # -----------------------------------
    # CHECKOUT
    # -----------------------------------

    @app.post("/checkout")
    @login_required
    def checkout():

        cart_data = session.get("cart", {})

        if not cart_data:

            flash(
                "Your cart is empty.",
                "warning"
            )

            return redirect(url_for("cart"))

        lines = []

        total = Decimal("0.00")

        for product_id, quantity in cart_data.items():

            product = db.session.get(
                Product,
                int(product_id)
            )

            if not product or int(quantity) > product.stock:

                flash(
                    "A product is unavailable or has insufficient stock. Please review your cart.",
                    "danger"
                )

                return redirect(url_for("cart"))

            subtotal = product.price * int(quantity)

            total += subtotal

            lines.append(
                f"{product.name} x {quantity} = {subtotal}"
            )

        order = Order(
            user_id=current_user.id,
            total=total,
            items_json="; ".join(lines)
        )

        db.session.add(order)

        for product_id, quantity in cart_data.items():

            product = db.session.get(
                Product,
                int(product_id)
            )

            product.stock -= int(quantity)

        db.session.commit()

        session["cart"] = {}

        flash(
            f"Demo order #{order.id} placed successfully. No payment was collected.",
            "success"
        )

        return redirect(url_for("index"))


    # -----------------------------------
    # HEALTH CHECK
    # -----------------------------------

    @app.get("/health")
    def health():

        return {
            "status": "ok"
        }, 200


    # -----------------------------------
    # DATABASE INITIALIZATION
    # -----------------------------------

    with app.app_context():

        db.create_all()

        if Product.query.count() == 0:

            samples = [

                Product(
                    name="Wireless Headphones",
                    description="Comfortable wireless headphones for everyday listening.",
                    price=Decimal("1499.00"),
                    category="Electronics",
                    stock=25,
                    image_url="/static/images/headphones.jpg"
                ),

                Product(
                    name="Smart Watch",
                    description="A demo smartwatch with fitness and notification features.",
                    price=Decimal("2299.00"),
                    category="Electronics",
                    stock=18,
                    image_url="/static/images/smartwatch.jpg"
                ),

                Product(
                    name="Running Shoes",
                    description="Lightweight everyday running shoes.",
                    price=Decimal("1899.00"),
                    category="Fashion",
                    stock=30,
                    image_url="/static/images/shoes.jpg"
                ),

                Product(
                    name="Travel Backpack",
                    description="A practical backpack for work and travel.",
                    price=Decimal("999.00"),
                    category="Accessories",
                    stock=12,
                    image_url="/static/images/backpack.jpg"
                )

            ]

            db.session.add_all(samples)

            db.session.commit()


    return app


# -----------------------------------
# APPLICATION ENTRY POINT
# -----------------------------------

app = create_app()


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG") == "1"
    )
