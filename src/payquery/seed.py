"""Generate a reproducible, FICTITIOUS dataset for a BNPL company.

Every name and number here is made up. The same seed always produces the same data,
so tests and evaluations are repeatable.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import date, timedelta

AS_OF = date(2026, 11, 15)  # "today" for the dataset: later installments are still scheduled
FIRST_ORDER_DAY = date(2026, 1, 1)
LAST_ORDER_DAY = date(2026, 10, 31)
INSTALLMENTS_PER_ORDER = 4
DAYS_BETWEEN_INSTALLMENTS = 14

COUNTRIES = ["US"] * 5 + ["CA"] * 2 + ["MX"] * 2 + ["BR"] * 2 + ["PE"]
FIRST_NAMES = [
    "Ava",
    "Liam",
    "Sofia",
    "Mateo",
    "Emma",
    "Lucas",
    "Mia",
    "Diego",
    "Olivia",
    "Noah",
    "Valentina",
    "Ethan",
    "Camila",
    "Gabriel",
    "Isabella",
    "Daniel",
    "Lucia",
    "Samuel",
    "Chloe",
    "Leo",
]
LAST_NAMES = [
    "Reyes",
    "Carter",
    "Silva",
    "Novak",
    "Moreno",
    "Bennett",
    "Rocha",
    "Foster",
    "Vargas",
    "Hayes",
    "Castillo",
    "Brooks",
    "Pereira",
    "Lambert",
    "Quispe",
    "Nolan",
    "Ortega",
    "Walsh",
    "Mendes",
    "Price",
]
MERCHANTS = [
    ("Northwind Apparel", "Fashion"),
    ("Urban Thread", "Fashion"),
    ("Velvet Lane", "Fashion"),
    ("Circuit Hub", "Electronics"),
    ("Pixel Point", "Electronics"),
    ("Volt Avenue", "Electronics"),
    ("Glow Theory", "Beauty"),
    ("Bloom & Co", "Beauty"),
    ("Pure Ritual", "Beauty"),
    ("Nest Studio", "Home"),
    ("Oak & Linen", "Home"),
    ("Casa Clara", "Home"),
    ("Peak Gear", "Sports"),
    ("Stride Lab", "Sports"),
    ("Tide Outfitters", "Sports"),
]
ORDER_RANGE_CENTS = {
    "Fashion": (3_000, 25_000),
    "Electronics": (8_000, 90_000),
    "Beauty": (2_000, 12_000),
    "Home": (5_000, 60_000),
    "Sports": (4_000, 40_000),
}


@dataclass
class Dataset:
    customers: list[tuple] = field(default_factory=list)
    merchants: list[tuple] = field(default_factory=list)
    orders: list[tuple] = field(default_factory=list)
    installments: list[tuple] = field(default_factory=list)


def split_amount(total_cents: int, parts: int = INSTALLMENTS_PER_ORDER) -> list[int]:
    """Split an amount into equal parts; the leftover cents go to the first part."""
    base, remainder = divmod(total_cents, parts)
    return [base + remainder] + [base] * (parts - 1)


def _random_day(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randint(0, (end - start).days))


def _installment_outcome(rng: random.Random, due: date, order_day: date, risk: float) -> tuple[str | None, str]:
    """Decide how an installment was paid. Riskier customers pay late more often."""
    if due > AS_OF:
        return None, "scheduled"
    p_overdue = 0.01 + 0.10 * risk
    p_late = 0.04 + 0.25 * risk
    roll = rng.random()
    if roll < p_overdue:
        return None, "overdue"
    if roll < p_overdue + p_late:
        paid = due + timedelta(days=rng.randint(1, 30))
        if paid > AS_OF:
            return None, "overdue"
        return paid.isoformat(), "paid_late"
    paid = max(order_day, due - timedelta(days=rng.randint(0, 3)))
    return paid.isoformat(), "paid_on_time"


def generate(seed: int = 42, n_customers: int = 300, n_orders: int = 2_000) -> Dataset:
    rng = random.Random(seed)
    data = Dataset()

    risks: dict[int, float] = {}
    signups: dict[int, date] = {}
    weights: list[float] = []
    for customer_id in range(1, n_customers + 1):
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        signup = _random_day(rng, date(2025, 1, 1), date(2026, 9, 30))
        limit = rng.choice([50_000, 100_000, 150_000, 250_000])
        data.customers.append((customer_id, name, rng.choice(COUNTRIES), signup.isoformat(), limit))
        risks[customer_id] = rng.betavariate(1.2, 6)  # most customers are low risk, a few are high
        signups[customer_id] = signup
        weights.append(rng.uniform(0.2, 3.0))  # some customers buy much more often than others

    for merchant_id, (name, category) in enumerate(MERCHANTS, start=1):
        data.merchants.append((merchant_id, name, category))

    raw_orders = []
    customer_ids = list(range(1, n_customers + 1))
    for _ in range(n_orders):
        customer_id = rng.choices(customer_ids, weights=weights)[0]
        merchant_id, _, category = data.merchants[rng.randrange(len(data.merchants))]
        start = max(FIRST_ORDER_DAY, signups[customer_id])
        order_day = _random_day(rng, start, LAST_ORDER_DAY)
        low, high = ORDER_RANGE_CENTS[category]
        amount = rng.randint(low, high)
        raw_orders.append((order_day, customer_id, merchant_id, amount))

    raw_orders.sort(key=lambda order: order[0])  # order ids grow with time, like a real system
    installment_id = 0
    for order_id, (order_day, customer_id, merchant_id, amount) in enumerate(raw_orders, start=1):
        data.orders.append((order_id, customer_id, merchant_id, order_day.isoformat(), amount))
        for number, part in enumerate(split_amount(amount), start=1):
            due = order_day + timedelta(days=DAYS_BETWEEN_INSTALLMENTS * (number - 1))
            paid, status = _installment_outcome(rng, due, order_day, risks[customer_id])
            installment_id += 1
            data.installments.append((installment_id, order_id, number, due.isoformat(), part, paid, status))

    return data
