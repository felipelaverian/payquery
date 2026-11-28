from collections import defaultdict

from payquery.seed import AS_OF, generate, split_amount


def test_split_amount_keeps_every_cent():
    assert split_amount(1003) == [253, 250, 250, 250]
    assert sum(split_amount(99_999)) == 99_999


def test_same_seed_gives_same_data():
    assert generate(seed=7).orders == generate(seed=7).orders
    assert generate(seed=7).orders != generate(seed=8).orders


def test_installments_add_up_to_the_order_amount():
    data = generate()
    paid = defaultdict(int)
    for _, order_id, _, _, amount, _, _ in data.installments:
        paid[order_id] += amount
    for order_id, _, _, _, amount in data.orders:
        assert paid[order_id] == amount


def test_status_matches_paid_date():
    for _, _, _, due, _, paid, status in generate().installments:
        if status in ("overdue", "scheduled"):
            assert paid is None
        else:
            assert paid is not None
        if status == "scheduled":
            assert due > AS_OF.isoformat()
        if status == "paid_late":
            assert paid > due


def test_orders_happen_after_signup():
    data = generate()
    signup = {c[0]: c[3] for c in data.customers}
    assert all(order_date >= signup[customer_id] for _, customer_id, _, order_date, _ in data.orders)
