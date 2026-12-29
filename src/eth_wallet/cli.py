"""Command-line interface for the Sepolia wallet."""

import argparse
import getpass
import sys

from web3.exceptions import Web3Exception

from eth_wallet.chain import connect, wait_for_status
from eth_wallet.keystore import KEYSTORE, create_account, load_address, load_private_key
from eth_wallet.transaction import build_transfer
from eth_wallet.validation import address, positive_amount


def run_create(args: argparse.Namespace) -> None:
    """Create a new encrypted account."""
    if KEYSTORE.exists():
        raise ValueError(f"An account already exists at {KEYSTORE}")

    password = getpass.getpass("New password (12+ characters): ")
    if len(password) < 12:
        raise ValueError("Password is too short.")
    if getpass.getpass("Repeat password: ") != password:
        raise ValueError("Passwords do not match.")

    print(f"Account created: {create_account(password)}")


def run_balance(args: argparse.Namespace) -> None:
    """Show the address and balance."""
    address = load_address()
    w3 = connect()
    wei = w3.eth.get_balance(address)
    print(f"Address: {address}\nBalance: {w3.from_wei(wei, 'ether')} Sepolia ETH")


def run_send(args: argparse.Namespace) -> None:
    """Show a transfer and ask for confirmation."""
    sender = load_address()
    w3 = connect()
    tx = build_transfer(w3, sender, args.to, args.amount)
    max_fee = w3.from_wei(tx["gas"] * tx["maxFeePerGas"], "ether")

    print("Network: Sepolia")
    print(f"From:    {sender}")
    print(f"To:      {tx['to']}")
    print(f"Amount:  {args.amount:f} ETH")
    print(f"Max fee: {max_fee:f} ETH")
    print(f"Max total: {args.amount + max_fee:f} ETH")

    if input('Type "yes" to send: ').strip().lower() != "yes":
        print("Cancelled.")
        return

    key = load_private_key(getpass.getpass("Password: "))
    signed = w3.eth.account.sign_transaction(tx, key)

    print(f"Transaction hash: {w3.to_hex(signed.hash)}")
    w3.eth.send_raw_transaction(signed.raw_transaction)
    print("Submitted. Waiting for a block...")
    print(f"Status: {wait_for_status(w3, signed.hash)}")


def build_parser() -> argparse.ArgumentParser:
    """Define the commands."""
    parser = argparse.ArgumentParser(prog="eth-wallet")
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create", help="Create an account")
    create.set_defaults(handler=run_create)

    balance = commands.add_parser("balance", help="Show address and balance")
    balance.set_defaults(handler=run_balance)

    send = commands.add_parser("send", help="send Sepolia ETH")
    send.add_argument("--to", required=True, type=address)
    send.add_argument("--amount", required=True, type=positive_amount)
    send.set_defaults(handler=run_send)

    return parser


def main() -> None:
    """Run the chosen command."""
    args = build_parser().parse_args()
    try:
        args.handler(args)
    except (ValueError, OSError, Web3Exception) as error:
        sys.exit(f"Error: {error}")
    except KeyboardInterrupt:
        sys.exit("\nCancelled.")
