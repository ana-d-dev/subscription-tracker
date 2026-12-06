from flask_wtf import FlaskForm
from wtforms import SelectField
from wtforms.fields.simple import SubmitField


CURRENCY_CHOICES = [
    ('EUR', 'EUR (€)'),
    ('USD', 'USD ($)'),
    ('GBP', 'GBP (£)'),
]

CURRENCY_LABELS = dict(CURRENCY_CHOICES)


class ProfileCurrencyForm(FlaskForm):
    currency = SelectField('Profile currency', choices=CURRENCY_CHOICES)
    save = SubmitField('Save')
