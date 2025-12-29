# Константы
DEFAULT_CURRENCY = "USD"
TAX_RATE = 0.21
COUPON_RULES = {
    "SAVE10": {
        "type": "percentage",
        "value": 0.10,
        "min_subtotal": 0
    },
    "SAVE20": {
        "type": "tiered_percentage",
        "tiers": [
            {"min_subtotal": 200, "value": 0.20},
            {"min_subtotal": 0, "value": 0.05}
        ]
    },
    "VIP": {
        "type": "fixed",
        "value": 50,
        "fallback": {"min_subtotal": 100, "value": 10}
    }
}


def parse_request(request: dict) -> tuple:
    """Извлекает и возвращает данные из запроса."""
    return (
        request.get("user_id"),
        request.get("items"),
        request.get("coupon"),
        request.get("currency")
    )


def validate_request(user_id, items) -> None:
    """Проверяет корректность входных данных."""
    if user_id is None:
        raise ValueError("user_id is required")

    if items is None:
        raise ValueError("items is required")

    if not isinstance(items, list):
        raise ValueError("items must be a list")

    if len(items) == 0:
        raise ValueError("items must not be empty")

    for item in items:
        if "price" not in item or "qty" not in item:
            raise ValueError("item must have price and qty")
        if item["price"] <= 0:
            raise ValueError("price must be positive")
        if item["qty"] <= 0:
            raise ValueError("qty must be positive")


def calculate_subtotal(items: list) -> int:
    """Рассчитывает общую стоимость товаров."""
    return sum(item["price"] * item["qty"] for item in items)


def calculate_discount(coupon: str, subtotal: int) -> int:
    """Рассчитывает размер скидки на основе купона."""
    if not coupon:
        return 0

    if coupon not in COUPON_RULES:
        raise ValueError("unknown coupon")

    rule = COUPON_RULES[coupon]

    if rule["type"] == "percentage":
        return int(subtotal * rule["value"])

    elif rule["type"] == "tiered_percentage":
        for tier in rule["tiers"]:
            if subtotal >= tier["min_subtotal"]:
                return int(subtotal * tier["value"])

    elif rule["type"] == "fixed":
        if subtotal >= rule["fallback"]["min_subtotal"]:
            return rule["value"]
        else:
            return rule["fallback"]["value"]

    return 0


def calculate_tax(amount: int) -> int:
    """Рассчитывает налог на указанную сумму."""
    return int(amount * TAX_RATE)


def generate_order_id(user_id, items_count: int) -> str:
    """Генерирует уникальный ID заказа."""
    return f"{user_id}-{items_count}-X"


def process_checkout(request: dict) -> dict:
    """Обрабатывает заказ и возвращает результат."""
    # 1. Парсинг запроса
    user_id, items, coupon, currency = parse_request(request)

    # 2. Установка значений по умолчанию
    if currency is None:
        currency = DEFAULT_CURRENCY

    # 3. Валидация
    validate_request(user_id, items)

    # 4. Расчеты
    subtotal = calculate_subtotal(items)
    discount = calculate_discount(coupon, subtotal)

    total_after_discount = max(subtotal - discount, 0)
    tax = calculate_tax(total_after_discount)
    total = total_after_discount + tax

    # 5. Генерация результата
    order_id = generate_order_id(user_id, len(items))

    return {
        "order_id": order_id,
        "user_id": user_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(items),
    }