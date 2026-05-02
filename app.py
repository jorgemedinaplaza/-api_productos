from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_swagger_ui import get_swaggerui_blueprint
import os

# -------------------------------------------------
# CONFIGURACIÓN APP
# -------------------------------------------------
app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'productos.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)

# -------------------------------------------------
# MODELO (ORM)
# -------------------------------------------------
class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200), nullable=False)
    precio = db.Column(db.Float, nullable=False)

# -------------------------------------------------
# SERIALIZADOR
# -------------------------------------------------
class ProductoSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Producto
        load_instance = True

producto_schema = ProductoSchema()
productos_schema = ProductoSchema(many=True)

# -------------------------------------------------
# ENDPOINTS CRUD
# -------------------------------------------------

# Crear producto
@app.route('/productos', methods=['POST'])
def crear_producto():
    data = request.get_json()
    nuevo = Producto(
        nombre=data['nombre'],
        descripcion=data['descripcion'],
        precio=data['precio']
    )
    db.session.add(nuevo)
    db.session.commit()
    return producto_schema.jsonify(nuevo), 201


# Listar productos
@app.route('/productos', methods=['GET'])
def listar_productos():
    productos = Producto.query.all()
    return productos_schema.jsonify(productos)


# Obtener producto por ID
@app.route('/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    producto = Producto.query.get_or_404(id)
    return producto_schema.jsonify(producto)


# Actualizar producto
@app.route('/productos/<int:id>', methods=['PUT'])
def actualizar_producto(id):
    producto = Producto.query.get_or_404(id)
    data = request.get_json()

    producto.nombre = data['nombre']
    producto.descripcion = data['descripcion']
    producto.precio = data['precio']

    db.session.commit()
    return producto_schema.jsonify(producto)


# Eliminar producto
@app.route('/productos/<int:id>', methods=['DELETE'])
def eliminar_producto(id):
    producto = Producto.query.get_or_404(id)
    db.session.delete(producto)
    db.session.commit()
    return jsonify({"mensaje": "Producto eliminado correctamente"})


# -------------------------------------------------
# SWAGGER CONFIG
# -------------------------------------------------
SWAGGER_URL = '/swagger'
API_URL = '/static/swagger.json'

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        'app_name': "API Productos"
    }
)

app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

# -------------------------------------------------
# MAIN
# -------------------------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)