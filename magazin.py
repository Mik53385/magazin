from flask import Flask, jsonify, request, session
from sqlalchemy import create_engine , Column, Integer , String
from sqlalchemy.orm import DeclarativeBase , Session
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager , create_access_token, jwt_required, get_jwt_identity
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'super_secret_key'
jwt = JWTManager(app)
connection_url = URL.create(
    "postgresql+psycopg2",
    username="postgres",
    password="1234",
    host="127.0.0.1",
    port=5432,
    database="mydb"
)
engine = create_engine(connection_url)
users = {}
class Base(DeclarativeBase):
    pass

@app.route("/")
def index():
    return "вам нужно зарегистрироваться"
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    if data['username']  in users:
        return jsonify({"пользователь уже создан"}),400
    users[data["username"]] = data["password"]
    return jsonify({"status":"ok"})
@app.route("/login", methods=['POST'])
def login():
    data = request.json
    if data['username'] not in users or users[data["username"]] != data["password"]:
        return  jsonify({'неверный логин или пароль'}),401
    token = create_access_token(identity=data['username'])
    return jsonify({'token':token})
@app.route("/protected")
@jwt_required()
def protected():
    current_user = get_jwt_identity()
    return jsonify({"current_user": current_user})
class Product(Base):
    __tablename__ = "product"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    price = Column(Integer)
    description = Column(String)
Base.metadata.create_all(engine)
@app.route("/product/add", methods=['POST'])
def add_product():
    data = request.json
    with Session(engine) as session:
        session.add(Product(name=data['name'], price=data['price'], description=data['description']))
        session.commit()
        return jsonify({"status":"ok"})
@app.route("/product/list", methods=['GET'])
def product_list():
    with Session(engine) as session:
        products = session.query(Product).all()
        result = [{"id": p.id, "name": p.name, "price": p.price, "description": p.description} for p in products]
        return jsonify({"products": result})
@app.route("/product/delete", methods=['DELETE'])
def product_delete():
    id = request.json["id"]

    with Session(engine) as session:
        session.query(Product).filter(Product.id == id).delete()
        session.commit()
        return jsonify({"status":"ok"})

@app.route("/product/update", methods=['PUT'])
def product_update():
    id = request.json["id"]
    with Session(engine) as session:
        session.query(Product).filter(Product.id == id).update({"name": request.json["name"], "price": request.json["price"], "description": request.json["description"]})
        session.commit()
        return jsonify({"status":"ok"})







if __name__ == "__main__":
    app.run(debug=True)

