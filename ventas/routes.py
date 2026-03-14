from flask import render_template, request
from . import ventas
from models import Pedidos, db
from sqlalchemy import func
import unicodedata

# SQLite strftime('%w'): 0=domingo, 1=lunes, ..., 6=sábado
DIAS = {
    'domingo': '0', 'lunes': '1', 'martes': '2',
    'miercoles': '3', 'miércoles': '3', 'jueves': '4',
    'viernes': '5', 'sabado': '6', 'sábado': '6'
}

MESES = {
    'enero': '01', 'febrero': '02', 'marzo': '03', 'abril': '04',
    'mayo': '05', 'junio': '06', 'julio': '07', 'agosto': '08',
    'septiembre': '09', 'octubre': '10', 'noviembre': '11', 'diciembre': '12'
}

MYSQL_DIAS = {
    'domingo': 1, 'lunes': 2, 'martes': 3,
    'miercoles': 4, 'jueves': 5, 'viernes': 6, 'sabado': 7
}


def _normalizar_texto(valor):
    normal = unicodedata.normalize('NFKD', valor or '')
    sin_acentos = ''.join(c for c in normal if not unicodedata.combining(c))
    return sin_acentos.strip().lower()


@ventas.route('/ventas')
def list_ventas():
    tipo = request.args.get('tipo', '').strip().lower()
    valor_raw = request.args.get('valor', '').strip()
    valor = _normalizar_texto(valor_raw)
    error = None
    dialecto = db.engine.dialect.name   # 'mysql', 'sqlite', 'postgresql', …

    if tipo == 'dia' and valor:
        clave_sqlite = DIAS.get(valor)
        clave_mysql  = MYSQL_DIAS.get(valor)
        if clave_sqlite is None:
            error = f'Día "{valor_raw}" no reconocido.'
            pedidos = []
        else:
            if dialecto == 'mysql':
                # MySQL DAYOFWEEK: 1=domingo, 2=lunes, …, 7=sábado
                pedidos = Pedidos.query.filter(
                    func.dayofweek(Pedidos.fecha) == clave_mysql
                ).order_by(Pedidos.fecha.desc()).all()
            elif dialecto == 'sqlite':
                pedidos = Pedidos.query.filter(
                    func.strftime('%w', Pedidos.fecha) == clave_sqlite
                ).order_by(Pedidos.fecha.desc()).all()
            else:
                # PostgreSQL: ISODOW lunes=1 … domingo=7
                isodow = {'lunes': 1, 'martes': 2, 'miercoles': 3,
                          'jueves': 4, 'viernes': 5, 'sabado': 6, 'domingo': 7}
                pedidos = Pedidos.query.filter(
                    func.extract('isodow', Pedidos.fecha) == isodow.get(valor, 0)
                ).order_by(Pedidos.fecha.desc()).all()

    elif tipo == 'mes' and valor:
        clave = MESES.get(valor)
        if clave is None:
            error = f'Mes "{valor_raw}" no reconocido.'
            pedidos = []
        else:
            mes_num = int(clave)
            if dialecto == 'sqlite':
                pedidos = Pedidos.query.filter(
                    func.strftime('%m', Pedidos.fecha) == clave
                ).order_by(Pedidos.fecha.desc()).all()
            else:
                # MySQL MONTH() y PostgreSQL EXTRACT(month) comparten esta sintaxis
                pedidos = Pedidos.query.filter(
                    func.month(Pedidos.fecha) == mes_num
                ).order_by(Pedidos.fecha.desc()).all()

    else:
        pedidos = Pedidos.query.order_by(Pedidos.fecha.desc()).all()

    total = sum(float(p.total or 0) for p in pedidos)

    return render_template('ventas/listaVentas.html',
                           pedidos=pedidos,
                           total=total,
                           tipo=tipo,
                           valor=valor_raw,
                           error=error)
