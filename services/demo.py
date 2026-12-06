from datetime import date, datetime, timedelta

from dateutil.relativedelta import relativedelta
from flask import session

from security.tokens import generate_subscription_id


DEMO_TIMEOUT = timedelta(minutes=30)
DEMO_LIMIT = 3


def _sample_subscriptions():
    today = date.today()

    def months_ago(months):
        return (today - relativedelta(months=months)).strftime('%d.%m.%Y')

    return [
        {
            'subscription_id': generate_subscription_id(),
            'service': 'Netflix',
            'price': 9.99,
            'currency': 'EUR',
            'category': 'streaming',
            'plan': 'Standard',
            'billing_cycle': 'monthly',
            'duration': 1,
            'started_on': months_ago(2),
            'next_payment': months_ago(1),
            'notes': 'Shared family plan.',
            'auto_renew': 'active',
            'created_at': months_ago(2),
            'updated_at': months_ago(2)
        },
        {
            'subscription_id': generate_subscription_id(),
            'service': 'Xbox Game Pass',
            'price': 14.99,
            'currency': 'USD',
            'category': 'gaming',
            'plan': 'Ultimate',
            'billing_cycle': 'monthly',
            'duration': 1,
            'started_on': months_ago(1),
            'next_payment': months_ago(0),
            'notes': '',
            'auto_renew': 'active',
            'created_at': months_ago(1),
            'updated_at': months_ago(1)
        }
    ]


def prepare_demo_session():
    now = datetime.now()

    if 'demo_last_activity' not in session:
        session['demo_last_activity'] = now.isoformat()
    else:
        last_activity = datetime.fromisoformat(
            session['demo_last_activity']
        )

        if now - last_activity > DEMO_TIMEOUT:
            session.pop('demo_all_subscriptions', None)

        session['demo_last_activity'] = now.isoformat()

    if 'demo_all_subscriptions' not in session:
        session['demo_all_subscriptions'] = _sample_subscriptions()
