"""Talk to Sepolia through an RPC provider."""

import os

from dotenv import load_dotenv
from web3 import Web3
from web3.exceptions import TimeExhausted

SEPOLIA_CHAIN_ID = 11155111


def connect() -> Web3:
    """Connect to the provider and check it is on Sepolia."""
    load_dotenv()
    url = os.getenv("SEPOLIA_RPC_URL")
    if not url:
        raise ValueError("SEPOLIA_RPC_URL is not set in .env")

    w3 = Web3(Web3.HTTPProvider(url, request_kwargs={"timeout": 10}))
    if not w3.is_connected():
        raise ConnectionError("Cannot reach the RPC provider.")
    if w3.eth.chain_id != SEPOLIA_CHAIN_ID:
        raise ValueError("Provider is not on Sepolia.")
    return w3


def wait_for_status(w3: Web3, tx_hash: bytes) -> str:
    """Wait for the transaction to be included in a block."""
    try:
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
    except TimeExhausted:
        return "PENDING (check the hash on a block explorer before retrying)"
    if receipt["status"] == 1:
        return f"SUCCESS in block {receipt['blockNumber']}"
    return "FAILED (reverted)"
