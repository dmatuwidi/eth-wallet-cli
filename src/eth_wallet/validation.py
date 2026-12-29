"""Validate user input."""

import argparse
from decimal import Decimal, InvalidOperation

from web3 import Web3


def positive_amount(text: str) -> Decimal:
    """Accept a positive ETH amount (at most to 18dp)."""
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("must be a number") from None

    if not amount.is_finite() or amount <= 0:
        raise argparse.ArgumentTypeError("must be greater than 0")

    if amount.as_tuple().exponent < -18:
        raise argparse.ArgumentTypeError("too many decimal places")

    return amount


def address(text: str) -> str:
    """Accept a valid, non-zero Ethereum address."""
    if not Web3.is_address(text) or int(text, 16) == 0:
        raise argparse.ArgumentTypeError("not a valid recipient address")

    digits = text[-40:]
    mixed_case = digits != digits.lower() and digits != digits.upper()
    if mixed_case and Web3.to_checksum_address(text.lower()) != "0x" + digits:
        raise argparse.ArgumentTypeError("checksum mismatch, check for a typo")

    return Web3.to_checksum_address(text.lower())
