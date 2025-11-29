from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pos.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ------------------------
# MODELES
# ------------------------

class MenuItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    price = db.Column(db.Float)
    category = db.Column(db.String(80))
    available = db.Column(db.Boolean, default=True)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    table_number = db.Column(db.String(20))
    status = db.Column(db.String(20), default="pending")
    created_at = db.Column(db.String(120))
    paid_at = db.Column(db.String(120), nullable=True)


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer)
    menu_item_id = db.Column(db.Integer)
    quantity = db.Column(db.Integer)
    price_at_order = db.Column(db.Float)


# ------------------------
# ROUTES PRINCIPALES
# ------------------------

@app.route("/")
def index():
    menu = MenuItem.query.all()
    return render_template("index.html", menu=menu)

@app.route("/add_to_order", methods=["POST"])
def add_to_order():
    order_id = request.form.get("order_id")
    item_id = request.form.get("item_id")

    if not order_id or order_id == "0":
        new_order = Order(
            table_number=request.form.get("table_number"),
            created_at=str(datetime.now())
        )
        db.session.add(new_order)
        db.session.commit()
        order_id = new_order.id

    item = MenuItem.query.get(item_id)

    new_item = OrderItem(
        order_id=order_id,
        menu_item_id=item.id,
        quantity=1,
        price_at_order=item.price
    )
    db.session.add(new_item)
    db.session.commit()

    return jsonify({"order_id": order_id})


@app.route("/orders")
def orders():
    orders = Order.query.all()
    return render_template("orders.html", orders=orders)


@app.route("/order/<int:order_id>")
def view_order(order_id):
    order = Order.query.get(order_id)
    items = OrderItem.query.filter_by(order_id=order_id).all()
    menu = MenuItem.query.all()
    return render_template("receipt.html", order=order, items=items, menu=menu)


@app.route("/dashboard")
def dashboard():
    total_sales = db.session.query(db.func.sum(OrderItem.price_at_order)).scalar()
    count_orders = db.session.query(db.func.count(Order.id)).scalar()
    return render_template("dashboard.html", total_sales=total_sales, count_orders=count_orders)


# ------------------------
# INITIALISATION DB
# ------------------------

@app.before_first_request
def init_db():
    db.create_all()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
