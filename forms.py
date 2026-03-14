from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    DecimalField,
    IntegerField,
    SelectField,
    SubmitField,
    HiddenField,
    DateField,
    RadioField,
    SelectMultipleField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Regexp


class ClienteForm(FlaskForm):
    id_cliente = HiddenField('id_cliente')
    nombre    = StringField('Nombre',    validators=[DataRequired(), Length(max=100)])
    direccion = StringField('Dirección', validators=[DataRequired(), Length(max=200)])
    telefono  = StringField('Teléfono',  validators=[DataRequired(), Length(max=20)])
    submit    = SubmitField('Guardar')


class PizzaForm(FlaskForm):
    id_pizza = HiddenField('id_pizza')
    tamano = SelectField(
        'Tamaño',
        choices=[('pequeña', 'Pequeña'), ('mediana', 'Mediana'), ('grande', 'Grande')],
        validators=[DataRequired()]
    )
    ingredientes = TextAreaField('Ingredientes', validators=[DataRequired()])
    precio = DecimalField('Precio', places=2, validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Guardar')


class PedidoForm(FlaskForm):
    id_cliente = SelectField('Cliente', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Crear pedido')


class DetallePedidoForm(FlaskForm):
    id_pizza  = SelectField('Pizza',     coerce=int, validators=[DataRequired()])
    cantidad  = IntegerField('Cantidad', validators=[DataRequired(), NumberRange(min=1)])
    submit    = SubmitField('Agregar')


class MenuPedidoForm(FlaskForm):
    nombre = StringField(
        'Nombre',
        validators=[
            DataRequired(message='El nombre es obligatorio.'),
            Length(min=2, max=100, message='El nombre debe tener entre 2 y 100 caracteres.'),
        ],
    )
    direccion = StringField(
        'Direccion',
        validators=[
            DataRequired(message='La direccion es obligatoria.'),
            Length(min=5, max=200, message='La direccion debe tener entre 5 y 200 caracteres.'),
        ],
    )
    telefono = StringField(
        'Telefono',
        validators=[
            DataRequired(message='El telefono es obligatorio.'),
            Length(min=10, max=20, message='El telefono debe tener entre 10 y 20 caracteres.'),
            Regexp(r'^[0-9\-\s\(\)\+]+$', message='Telefono invalido. Solo usa numeros y simbolos + - ( ).'),
        ],
    )
    fecha = DateField(
        'Fecha',
        format='%Y-%m-%d',
        validators=[DataRequired(message='La fecha es obligatoria.')],
    )
    tamano = RadioField(
        'Tamano',
        choices=[('40', 'Chica'), ('80', 'Mediana'), ('120', 'Grande')],
        validators=[DataRequired(message='Selecciona un tamano.')],
    )
    ingredientes = SelectMultipleField(
        'Ingredientes',
        choices=[('Jamón', 'Jamón'), ('Piña', 'Piña'), ('Champiñones', 'Champiñones')],
        validators=[Optional()],
    )
    cantidad = IntegerField(
        'Cantidad',
        validators=[
            DataRequired(message='La cantidad es obligatoria.'),
            NumberRange(min=1, max=99, message='La cantidad debe estar entre 1 y 99.'),
        ],
    )
