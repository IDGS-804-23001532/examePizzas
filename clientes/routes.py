from flask import render_template, request, redirect, url_for, flash
from . import clientes
import forms
from models import Clientes as ClientesModel, db


def _cargar_cliente_en_form(form, cliente_id):
    cliente = ClientesModel.query.get_or_404(cliente_id)
    form.id_cliente.data = cliente.id_cliente
    form.nombre.data     = cliente.nombre
    form.direccion.data  = cliente.direccion
    form.telefono.data   = cliente.telefono
    return cliente


@clientes.route('/clientes')
def list_clientes():
    lista = ClientesModel.query.all()
    return render_template('clientes/listaClientes.html', clientes=lista)


@clientes.route('/agregarCliente', methods=['GET', 'POST'])
def agregar():
    form = forms.ClienteForm()
    if request.method == 'POST' and form.validate():
        nuevo = ClientesModel(
            nombre    = form.nombre.data,
            direccion = form.direccion.data,
            telefono  = form.telefono.data
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('Cliente agregado', 'success')
        return redirect(url_for('clientes.list_clientes'))
    return render_template('clientes/clientes.html', form=form)


@clientes.route('/modificarCliente', methods=['GET', 'POST'])
def modificarCliente():
    form = forms.ClienteForm()
    if request.method == 'GET':
        _cargar_cliente_en_form(form, request.args.get('id'))
    elif form.validate():
        cliente = ClientesModel.query.get(form.id_cliente.data)
        cliente.nombre    = form.nombre.data
        cliente.direccion = form.direccion.data
        cliente.telefono  = form.telefono.data
        db.session.commit()
        flash('Cliente actualizado', 'success')
        return redirect(url_for('clientes.list_clientes'))
    return render_template('clientes/modificar.html', form=form)


@clientes.route('/eliminarCliente', methods=['GET', 'POST'])
def eliminarCliente():
    form = forms.ClienteForm()
    if request.method == 'GET':
        _cargar_cliente_en_form(form, request.args.get('id'))
    elif request.method == 'POST':
        cliente = ClientesModel.query.get(form.id_cliente.data)
        if cliente:
            db.session.delete(cliente)
            db.session.commit()
            flash('Cliente eliminado', 'success')
        return redirect(url_for('clientes.list_clientes'))
    return render_template('clientes/eliminar.html', form=form)
