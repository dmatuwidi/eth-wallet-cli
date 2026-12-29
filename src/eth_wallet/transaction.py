"""Build an unsigned ETH transfer."""

from decimal import Decimal

from web3 import Web3


def build_transfer(w3: Web3, sender: str, to: str, amount: Decimal) -> dict:
    """Return the transaction, or raise if it cannot be afforded."""
    if w3.eth.get_code(to):
        raise ValueError("Recipient has contract code, which is not supported.")

    value = w3.to_wei(amount, "ether")
    balance = w3.eth.get_balance(sender)
    if value >= balance:
        raise ValueError("Not enough ETH for the amount plus the fee.")

    tip = w3.eth.max_priority_fee
    base = w3.eth.get_block("latest")["baseFeePerGas"]
    tx = {
        "chainId": w3.eth.chain_id,
        "from": sender,
        "to": to,
        "value": value,
        "nonce": w3.eth.get_transaction_count(sender, "pending"),
        "maxPriorityFeePerGas": tip,
        "maxFeePerGas": 2 * base + tip,
    }
    tx["gas"] = w3.eth.estimate_gas(tx)

    if value + tx["gas"] * tx["maxFeePerGas"] > balance:
        raise ValueError("Not enough ETH for the amount plus the fee.")

    return tx
