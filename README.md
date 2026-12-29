# Sepolia ETH wallet
For testnet use only.

## Requirements
* Python 3.14
* uv
* An internet connection.

## Setup
It is recommended to create a virtual environment.

```
uv sync
cp .env.example .env
```

## Usage
```
eth-wallet create
eth-wallet balance
eth-wallet send --to ADDRESS --amount 0.001
```

Fund the new address from a Sepolia faucet before sending.
The encrypted key is stored in ~/.eth-wallet/keystore.json.

## Third-party software
- web3.py >= 8.0.0: RPC, accounts and signing
- python-dotenv: loads .env
- uv: environment and dependencies
- Their dependencies, with exact versions, are listed in uv.lock
- Default RPC provider: PublicNode

## Limitations
One account, native ETH only, no recovery, no replacement of stuck transactions.