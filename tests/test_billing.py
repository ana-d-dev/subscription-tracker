from datetime import date
from decimal import Decimal

from services.billing import calculate_next_payment, monthly_amount
from services.insights import build_summary


def test_calculate_next_payment():
    started_on = date(2027, 1, 1)
    assert calculate_next_payment(3, started_on, 'monthly') == date(2027, 4, 1)


def test_monthly_amount():
    assert monthly_amount(120, 1, 'yearly') == Decimal('10.00')
    assert monthly_amount(30, 3, 'monthly') == Decimal('10.00')
    assert monthly_amount(10, 1, 'weekly') == Decimal('40.00')


def test_summary_totals_by_currency():
    subscriptions = [
        {'price': 9.99, 'currency': 'EUR', 'monthly': Decimal('9.99'), 'category': 'streaming'},
        {'price': 120.00, 'currency': 'USD', 'monthly': Decimal('10.00'), 'category': 'gaming'},
    ]

    summary = build_summary(subscriptions)

    assert summary['totals']['EUR'] == Decimal('9.99')
    assert summary['totals']['USD'] == Decimal('120.00')
    assert summary['monthly']['USD'] == Decimal('10.00')
    assert summary['count'] == 2
