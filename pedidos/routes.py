import datetime
from flask import render_template, request, redirect, url_for, flash, session
from . import pedidos
from models import db, Clientes, Pizzas, Pedidos, DetallePedido
import forms

PRECIOS = {"40": 40,       "80": 80,       "120": 120}
TAMANOS = {"40": "Chica",  "80": "Mediana", "120": "Grande"}


def _get_pedido_session():
    return session.get('pedido', {
        'nombre': '', 'direccion': '', 'telefono': '', 'fecha': '', 'pizzas': []
    })


def _build_menu_context(form):
    pedido = _get_pedido_session()
    pizzas = pedido['pizzas']
    total = sum(p['subtotal'] for p in pizzas)
    ventas = session.get('ventas_dia', [])
    total_d = sum(v['total'] for v in ventas)
    hoy = datetime.date.today().isoformat()
    return {
        'pedido_session': pedido if pedido['nombre'] else None,
        'pizzas_session': pizzas,
        'total_session': total,
        'ventas_dia': ventas,
        'total_dia': total_d,
        'hoy': hoy,
        'form': form,
    }


def _hydrate_menu_form_from_session(form):
    pedido = _get_pedido_session()
    if not form.nombre.data:
        form.nombre.data = pedido.get('nombre', '')
    if not form.direccion.data:
        form.direccion.data = pedido.get('direccion', '')
    if not form.telefono.data:
        form.telefono.data = pedido.get('telefono', '')
    if not form.fecha.data:
        fecha = pedido.get('fecha', '')
        if fecha:
            try:
                form.fecha.data = datetime.datetime.strptime(fecha, "%Y-%m-%d").date()
            except ValueError:
                form.fecha.data = datetime.date.today()
        else:
            form.fecha.data = datetime.date.today()
    if not form.tamano.data:
        form.tamano.data = '40'
    if not form.cantidad.data:
        form.cantidad.data = 1


@pedidos.route("/")
def menu():
    form = forms.MenuPedidoForm()
    _hydrate_menu_form_from_session(form)
    return render_template("menu.html", **_build_menu_context(form))


@pedidos.route("/agregarPizza", methods=["POST"])
def agregarPizza():
    form = forms.MenuPedidoForm()
    if not form.validate_on_submit():
        flash('Corrige los datos del formulario para agregar la pizza.', 'warning')
        for field_errors in form.errors.values():
            for error in field_errors:
                flash(error, 'error')
        return render_template("menu.html", **_build_menu_context(form)), 400

    pedido = _get_pedido_session()
    pedido['nombre'] = form.nombre.data.strip()
    pedido['direccion'] = (form.direccion.data or '').strip()
    pedido['telefono'] = form.telefono.data.strip()
    fecha_data = form.fecha.data or datetime.date.today()
    pedido['fecha'] = fecha_data.isoformat()

    tamano_val = form.tamano.data
    ingredientes = form.ingredientes.data or []
    cantidad = form.cantidad.data
    subtotal     = (PRECIOS.get(tamano_val, 40) + len(ingredientes) * 10) * cantidad

    pedido['pizzas'].append({
        'tamano'      : TAMANOS[tamano_val],
        'tamano_val'  : tamano_val,
        'ingredientes': ', '.join(ingredientes) if ingredientes else '',
        'cantidad'    : cantidad,
        'subtotal'    : subtotal
    })
    session['pedido'] = pedido
    return redirect(url_for('pedidos.menu'))


@pedidos.route("/quitarPizza", methods=["POST"])
def quitarPizza():
    idx    = int(request.form.get('index', -1))
    pedido = _get_pedido_session()
    if 0 <= idx < len(pedido['pizzas']):
        pedido['pizzas'].pop(idx)
    session['pedido'] = pedido
    return redirect(url_for('pedidos.menu'))


@pedidos.route("/cancelarPedido", methods=["POST"])
def cancelarPedido():
    session.pop('pedido', None)
    return redirect(url_for('pedidos.menu'))


@pedidos.route("/terminarPedido", methods=["POST"])
def terminarPedido():
    pedido = _get_pedido_session()
    if not pedido['pizzas']:
        flash('Agrega al menos una pizza.', 'warning')
        return redirect(url_for('pedidos.menu'))

    if not pedido.get('nombre') or not pedido.get('direccion') or not pedido.get('telefono'):
        flash('Completa nombre, direccion y telefono antes de terminar el pedido.', 'warning')
        return redirect(url_for('pedidos.menu'))

    cliente = Clientes.query.filter_by(telefono=pedido['telefono']).first()
    if not cliente:
        cliente = Clientes(nombre=pedido['nombre'],
                           direccion=pedido['direccion'],
                           telefono=pedido['telefono'])
        db.session.add(cliente)
        db.session.flush()

    try:
        fecha = datetime.datetime.strptime(pedido['fecha'], "%Y-%m-%d") \
            if pedido['fecha'] else datetime.datetime.now()
    except ValueError:
        flash('La fecha del pedido no es valida.', 'error')
        return redirect(url_for('pedidos.menu'))
    total = sum(p['subtotal'] for p in pedido['pizzas'])

    nuevo_pedido = Pedidos(id_cliente=cliente.id_cliente, fecha=fecha, total=total)
    db.session.add(nuevo_pedido)
    db.session.flush()

    for item in pedido['pizzas']:
        ing_str     = item['ingredientes'] or 'Sin extras'
        n_ing       = len(item['ingredientes'].split(', ')) if item['ingredientes'] else 0
        precio_unit = PRECIOS.get(item['tamano_val'], 40) + n_ing * 10
        pizza = Pizzas.query.filter_by(
            tamano=item['tamano'], ingredientes=ing_str, precio=precio_unit).first()
        if not pizza:
            pizza = Pizzas(tamano=item['tamano'], ingredientes=ing_str, precio=precio_unit)
            db.session.add(pizza)
            db.session.flush()
        db.session.add(DetallePedido(
            id_pedido=nuevo_pedido.id_pedido,
            id_pizza=pizza.id_pizza,
            cantidad=item['cantidad'],
            subtotal=item['subtotal']
        ))

    db.session.commit()

    ventas = session.get('ventas_dia', [])
    ventas.append({'cliente': pedido['nombre'], 'total': total})
    session['ventas_dia'] = ventas

    session.pop('pedido', None)
    flash(f'Pedido #{nuevo_pedido.id_pedido} guardado correctamente', 'success')
    return redirect(url_for('pedidos.menu'))
