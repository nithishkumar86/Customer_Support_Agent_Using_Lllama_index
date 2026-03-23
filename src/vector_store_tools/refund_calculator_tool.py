# ─────────────────────────────────────────
# Calculator Tool
# ─────────────────────────────────────────
def calculate_refund(amount: float, fee_percent: float) -> str:
    """
    Calculate final refund amount after deducting processing fee.
    Use this tool when:
    - Customer asks to calculate refund amount
    - Customer wants to know how much they will receive back
    - Processing fee needs to be deducted from refund amount
    Input: amount (original product price in Rs.), fee_percent (processing fee percentage)
    Output: processing fee amount and final refund amount
    Example: amount=2500, fee_percent=10 means customer gets Rs.2250 back
    """
    processing_fee = round(amount * fee_percent / 100, 2)
    final_refund   = round(amount - processing_fee, 2)
    return f"""
Refund Calculation:
Original Amount  : Rs.{amount}
Processing Fee   : Rs.{processing_fee} ({fee_percent}%)
Final Refund     : Rs.{final_refund}
    """.strip()