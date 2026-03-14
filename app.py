from flask import Flask
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from config import DevelopmentConfig
from models import db

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

db.init_app(app)
csrf = CSRFProtect(app)
migrate = Migrate(app, db)

# ── Blueprints ──────────────────────────────────────────────
from pedidos  import pedidos  as pedidos_bp
from clientes import clientes as clientes_bp
from pizzas   import pizzas   as pizzas_bp
from ventas   import ventas   as ventas_bp

app.register_blueprint(pedidos_bp)
app.register_blueprint(clientes_bp)
app.register_blueprint(pizzas_bp)
app.register_blueprint(ventas_bp)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run()
