from flask import render_template, request, redirect, url_for, flash
from . import pizzas
import forms
from models import Pizzas as PizzasModel, db


def _cargar_pizza_en_form(form, pizza_id):
    pizza = PizzasModel.query.get_or_404(pizza_id)
    form.id_pizza.data     = pizza.id_pizza
    form.tamano.data       = pizza.tamano
    form.ingredientes.data = pizza.ingredientes
    form.precio.data       = pizza.precio
    return pizza


@pizzas.route('/pizzas')
def list_pizzas():
    lista = PizzasModel.query.all()
    return render_template('pizzas/listaPizzas.html', pizzas=lista)


@pizzas.route('/agregarPizzaCatalogo', methods=['GET', 'POST'])
def agregar():
    form = forms.PizzaForm()
    if request.method == 'POST' and form.validate():
        nueva = PizzasModel(
            tamano       = form.tamano.data,
            ingredientes = form.ingredientes.data,
            precio       = form.precio.data
        )
        db.session.add(nueva)
        db.session.commit()
        flash('Pizza agregada al catálogo', 'success')
        return redirect(url_for('pizzas.list_pizzas'))
    return render_template('pizzas/pizzas.html', form=form)


@pizzas.route('/modificarPizza', methods=['GET', 'POST'])
def modificarPizza():
    form = forms.PizzaForm()
    if request.method == 'GET':
        _cargar_pizza_en_form(form, request.args.get('id'))
    elif form.validate():
        pizza = PizzasModel.query.get(form.id_pizza.data)
        pizza.tamano       = form.tamano.data
        pizza.ingredientes = form.ingredientes.data
        pizza.precio       = form.precio.data
        db.session.commit()
        flash('Pizza actualizada', 'success')
        return redirect(url_for('pizzas.list_pizzas'))
    return render_template('pizzas/modificar.html', form=form)


@pizzas.route('/eliminarPizza', methods=['GET', 'POST'])
def eliminarPizza():
    form = forms.PizzaForm()
    if request.method == 'GET':
        _cargar_pizza_en_form(form, request.args.get('id'))
    elif request.method == 'POST':
        pizza = PizzasModel.query.get(form.id_pizza.data)
        if pizza:
            db.session.delete(pizza)
            db.session.commit()
            flash('Pizza eliminada', 'success')
        return redirect(url_for('pizzas.list_pizzas'))
    return render_template('pizzas/eliminar.html', form=form)
