from datetime import date
from decimal import Decimal

from services.billing import monthly_amount, parse_date, upcoming_payment

CURRENCIES = ('EUR', 'USD', 'GBP')

CATEGORY_COLORS = {
    'streaming': '#4918a0',
    'music': '#81134f',
    'gaming': '#921616',
    'food': '#814f13',
    'security': '#0f624b',
    'cloud': '#115973',
    'productivity': '#1831a0',
    'education': '#106a20',
    'news': '#5e660f',
    'fitness': '#336f11',
    'other': '#9318a0',
}


def _category_chart(category_rows):
    total = sum(amount for _, amount in category_rows)

    if not total:
        return '', ''

    stops = []
    cursor = 0.0

    for name, amount in category_rows:
        span = amount / total * 360
        color = CATEGORY_COLORS.get(name, '#94a3b8')
        stops.append(f'{color} {cursor:.2f}deg {cursor + span:.2f}deg')
        cursor += span

    gradient = f"conic-gradient({', '.join(stops)})"
    summary = ', '.join(f'{name} {amount}' for name, amount in category_rows)
    return gradient, summary


def prepare_subscriptions(rows, today=None):
    today = today or date.today()
    prepared = []

    for row in rows:
        item = dict(row)
        started_on = parse_date(item.get('started_on'))
        payment = upcoming_payment(
            started_on,
            item.get('duration'),
            item.get('billing_cycle'),
            today,
        )

        if payment is None:
            payment = parse_date(item.get('next_payment'))

        item['next_payment'] = payment
        item['days_until'] = (payment - today).days if payment else None
        item['monthly'] = monthly_amount(
            item.get('price'),
            item.get('duration'),
            item.get('billing_cycle'),
        )
        prepared.append(item)

    prepared.sort(key=lambda item: (item['next_payment'] is None, item['next_payment'] or date.max))
    return prepared


def build_summary(subscriptions):
    monthly = {currency: Decimal('0') for currency in CURRENCIES}
    totals = {currency: Decimal('0') for currency in CURRENCIES}
    used_currencies = set()
    categories = {}
    next_item = None

    for item in subscriptions:
        currency = item.get('currency')

        if currency in monthly:
            used_currencies.add(currency)
            totals[currency] += Decimal(str(item.get('price') or 0))
            monthly[currency] += item.get('monthly') or Decimal('0')

        category = item.get('category') or 'other'
        categories[category] = categories.get(category, 0) + 1

        if item.get('next_payment') is not None:
            if next_item is None or item['next_payment'] < next_item['next_payment']:
                next_item = item

    category_rows = sorted(categories.items(), key=lambda entry: (-entry[1], entry[0]))
    category_gradient, category_summary = _category_chart(category_rows)

    return {
        'monthly': monthly,
        'totals': totals,
        'currencies': [currency for currency in CURRENCIES if currency in used_currencies],
        'count': len(subscriptions),
        'categories': category_rows,
        'category_gradient': category_gradient,
        'category_summary': category_summary,
        'next_item': next_item,
    }
