from flask import Blueprint

detalle_pedido = Blueprint('detallePedido', __name__,
                           template_folder='templates',
                           static_folder='static')

from . import routes
