import stripe

from config.settings import API_KEY

stripe.api_key = API_KEY


def create_stripe_price(amount):
    """Создает цену в страйпе."""

    return stripe.Price.create(
        currency="rub",
        unit_amount=int(round(amount * 100)),
        product_data={"name": "payment"},
    )

def create_stripe_session(price):
    """Создает сессию на оплату в страйпе."""
    session = stripe.checkout.Session.create(
        success_url="http://127.0.0.1:8000/",
        line_items=[{"price": price.id, "quantity": 1}],
        mode="payment",
    )
    return session.id, session.url

