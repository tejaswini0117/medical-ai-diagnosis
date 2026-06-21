from backend import config


def generate_report_text(predicted_class: str, confidence: float) -> str:
    """
    Generate a formatted AI diagnosis report.

    Args:
        predicted_class (str): Predicted disease class.
        confidence (float): Prediction confidence percentage.

    Returns:
        str: Formatted report text.
    """

    if confidence >= 85:
        level = "HIGH"
    elif confidence >= 60:
        level = "MODERATE"
    else:
        level = "LOW"

    description = config.REPORT_TEMPLATES.get(
        predicted_class,
        "No clinical description available."
    )

    report = (
        f"PRIMARY FINDING: {predicted_class.upper()}\n"
        f"AI Confidence  : {confidence:.2f}%\n"
        f"Confidence Level: {level}\n\n"
        f"{description}\n\n"
        f"--- {config.DISCLAIMER} ---"
    )

    return report