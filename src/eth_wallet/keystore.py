"""Create and read the encrypted account file."""

import json
import os
from pathlib import Path

from web3 import Web3

KEYSTORE = Path.home() / ".eth-wallet" / "keystore.json"


def create_account(password: str) -> str:
    """Create an account, store it encrypted, and return its address."""
    account = Web3().eth.account.create()
    encrypted = Web3().eth.account.encrypt(account.key, password)

    KEYSTORE.parent.mkdir(mode=0o700, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL  # fail if the file exists
    with os.fdopen(os.open(KEYSTORE, flags, 0o600), "w") as file:
        json.dump(encrypted, file)

    return account.address


def load_address() -> str:
    """Read the public address."""
    if not KEYSTORE.exists():
        raise ValueError("No account found. Run `eth-wallet create`")
    data = json.loads(KEYSTORE.read_text())
    return Web3.to_checksum_address(data["address"])


def load_private_key(password: str) -> bytes:
    """Decrypt the private key. A wrong password raises ValueError."""
    data = json.loads(KEYSTORE.read_text())
    return Web3().eth.account.decrypt(data, password)
