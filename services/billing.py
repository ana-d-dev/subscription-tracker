from datetime import date, datetime
from decimal import Decimal
from dateutil.relativedelta import relativedelta

CYCLE_STEPS = {
    'days': relativedelta(days=1),
    'weekly': relativedelta(weeks=1),
    'monthly': relativedelta(months=1),
    'yearly': relativedelta(years=1),
}

MONTHS_PER_CYCLE = {
    'days': Decimal('30'),
    'weekly': Decimal('4'),
    'monthly': Decimal('1'),
    'yearly': Decimal('1') / Decimal('12'),
}

def calculate_next_payment(duration, started_on, billing_cycle):

    if billing_cycle == 'days':
        result = started_on + relativedelta(days=duration)
        return result

    elif billing_cycle == 'weekly':
        result = started_on + relativedelta(weeks=duration)
        return result

    elif billing_cycle == 'monthly':
        result = started_on + relativedelta(months=duration)
        return result

    elif billing_cycle == 'yearly':
        result = started_on + relativedelta(years=duration)
        return result

    return None



def parse_date(value):
    if not value:
        return None

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    for date_format in ('%d.%m.%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(str(value), date_format).date()
        except ValueError:
            continue

    return None


def upcoming_payment(started_on, duration, billing_cycle, today=None):
    payment = calculate_next_payment(duration, started_on, billing_cycle)

    if payment is None:
        return None

    step = CYCLE_STEPS.get(billing_cycle)

    if step is None or duration < 1:
        return payment

    today = today or date.today()
    cycle_length = step * duration

    for _ in range(10000):
        if payment >= today:
            break
        payment += cycle_length

    return payment


def monthly_amount(price, duration, billing_cycle):
    if price is None or not duration or billing_cycle not in MONTHS_PER_CYCLE:
        return Decimal('0')

    cycles_per_month = MONTHS_PER_CYCLE[billing_cycle]
    amount = (Decimal(str(price)) / Decimal(duration)) * cycles_per_month
    return amount.quantize(Decimal('0.01'))


