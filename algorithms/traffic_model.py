def predict_traffic_multiplier(hour: int, is_weekend: int, is_rainy: int) -> float:
    """Linear Regression model predicting congestion multiplier (1.0 = clear)."""
    is_rush = 1 if (8 <= hour <= 10 or 17 <= hour <= 20) else 0

    w0_bias = 1.0
    w1_rush = 0.85
    w2_weekend = -0.25
    w3_rain = 0.60

    multiplier = w0_bias + (w1_rush * is_rush) + (w2_weekend * is_weekend) + (w3_rain * is_rainy)
    return max(1.0, round(multiplier, 2))