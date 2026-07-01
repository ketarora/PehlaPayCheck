"""Section 10(13A) / Rule 2A — HRA exemption (old regime only)."""


def calculate_hra_exemption(
    basic: float,
    hra_received: float,
    rent_paid: float,
    is_metro: bool,
) -> float:
    if rent_paid <= 0 or hra_received <= 0:
        return 0.0

    ten_percent_basic = 0.10 * basic
    rent_minus_ten_percent = max(rent_paid - ten_percent_basic, 0.0)
    percentage_of_basic = (0.50 if is_metro else 0.40) * basic

    return round(max(min(hra_received, rent_minus_ten_percent, percentage_of_basic), 0.0), 2)
