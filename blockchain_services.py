"""
Blockchain Integration Services
Place this in apps/blockchain/services.py
"""

import os
import json
from web3 import Web3
from web3.middleware import geth_poa_middleware
from eth_account import Account
from eth_account.messages import encode_defunct
from cryptography.fernet import Fernet
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class EthereumService:
    """Service for interacting with Ethereum blockchain"""
    
    def __init__(self, use_testnet=False):
        if use_testnet:
            self.rpc_url = getattr(settings, 'ETHEREUM_TESTNET_RPC_URL', 
                                 'https://sepolia.infura.io/v3/YOUR_PROJECT_ID')
        else:
            self.rpc_url = getattr(settings, 'ETHEREUM_RPC_URL', 
                                 'https://mainnet.infura.io/v3/YOUR_PROJECT_ID')
        
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        # Add middleware for testnet
        if use_testnet:
            self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        self.is_connected = self.w3.is_connected()
        if not self.is_connected:
            logger.error("Failed to connect to Ethereum blockchain")
    
    def get_balance(self, address):
        """Get ETH balance for an address"""
        if not self.is_connected:
            return None
        
        try:
            balance_wei = self.w3.eth.get_balance(address)
            balance_eth = self.w3.from_wei(balance_wei, 'ether')
            return float(balance_eth)
        except Exception as e:
            logger.error(f"Error getting balance for {address}: {e}")
            return None
    
    def get_transaction(self, tx_hash):
        """Get transaction details"""
        if not self.is_connected:
            return None
        
        try:
            tx = self.w3.eth.get_transaction(tx_hash)
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            return {
                'transaction': tx,
                'receipt': receipt,
                'status': receipt['status'],
                'gas_used': receipt['gasUsed'],
                'effective_gas_price': receipt.get('effectiveGasPrice', 0)
            }
        except Exception as e:
            logger.error(f"Error getting transaction {tx_hash}: {e}")
            return None
    
    def create_wallet(self):
        """Create a new Ethereum wallet"""
        try:
            account = Account.create()
            return {
                'address': account.address,
                'private_key': account.key.hex(),
                'public_key': account.public_key.to_hex()
            }
        except Exception as e:
            logger.error(f"Error creating wallet: {e}")
            return None
    
    def send_transaction(self, from_address, to_address, amount_wei, private_key):
        """Send ETH transaction"""
        if not self.is_connected:
            return None
        
        try:
            # Get nonce
            nonce = self.w3.eth.get_transaction_count(from_address)
            
            # Build transaction
            tx = {
                'nonce': nonce,
                'to': to_address,
                'value': amount_wei,
                'gas': 21000,  # Standard gas limit for ETH transfer
                'gasPrice': self.w3.eth.gas_price,
                'chainId': self.w3.eth.chain_id
            }
            
            # Sign transaction
            signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            
            return {
                'transaction_hash': tx_hash.hex(),
                'status': 'pending'
            }
        except Exception as e:
            logger.error(f"Error sending transaction: {e}")
            return None


class TokenService:
    """Service for interacting with ERC-20 tokens"""
    
    # ERC-20 ABI (simplified)
    ERC20_ABI = [
        {
            "constant": True,
            "inputs": [{"name": "_owner", "type": "address"}],
            "name": "balanceOf",
            "outputs": [{"name": "balance", "type": "uint256"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "decimals",
            "outputs": [{"name": "", "type": "uint8"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "symbol",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "name",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        }
    ]
    
    def __init__(self, ethereum_service):
        self.w3 = ethereum_service.w3
        self.ethereum_service = ethereum_service
    
    def get_token_balance(self, contract_address, wallet_address):
        """Get token balance for a wallet"""
        try:
            contract = self.w3.eth.contract(
                address=contract_address,
                abi=self.ERC20_ABI
            )
            
            balance = contract.functions.balanceOf(wallet_address).call()
            decimals = contract.functions.decimals().call()
            
            return {
                'balance': balance,
                'balance_formatted': balance / (10 ** decimals),
                'decimals': decimals
            }
        except Exception as e:
            logger.error(f"Error getting token balance: {e}")
            return None
    
    def get_token_info(self, contract_address):
        """Get token information"""
        try:
            contract = self.w3.eth.contract(
                address=contract_address,
                abi=self.ERC20_ABI
            )
            
            return {
                'name': contract.functions.name().call(),
                'symbol': contract.functions.symbol().call(),
                'decimals': contract.functions.decimals().call()
            }
        except Exception as e:
            logger.error(f"Error getting token info: {e}")
            return None


class WalletSecurityService:
    """Service for wallet security operations"""
    
    def __init__(self):
        # In production, store this securely (environment variable, key management service)
        self.encryption_key = os.environ.get('WALLET_ENCRYPTION_KEY', Fernet.generate_key())
        self.cipher_suite = Fernet(self.encryption_key.encode())
    
    def encrypt_private_key(self, private_key):
        """Encrypt a private key"""
        try:
            encrypted_key = self.cipher_suite.encrypt(private_key.encode())
            return encrypted_key.decode()
        except Exception as e:
            logger.error(f"Error encrypting private key: {e}")
            return None
    
    def decrypt_private_key(self, encrypted_private_key):
        """Decrypt a private key"""
        try:
            decrypted_key = self.cipher_suite.decrypt(encrypted_private_key.encode())
            return decrypted_key.decode()
        except Exception as e:
            logger.error(f"Error decrypting private key: {e}")
            return None
    
    def validate_address(self, address, blockchain='ethereum'):
        """Validate blockchain address format"""
        if blockchain == 'ethereum':
            return Web3.is_address(address)
        elif blockchain == 'bitcoin':
            # Basic Bitcoin address validation
            return (len(address) >= 26 and len(address) <= 35 and 
                   (address.startswith('1') or address.startswith('3') or address.startswith('bc1')))
        return False


class BlockchainDataService:
    """Service for fetching blockchain data"""
    
    def __init__(self):
        self.ethereum_service = EthereumService()
        self.token_service = TokenService(self.ethereum_service)
        self.security_service = WalletSecurityService()
    
    def get_wallet_info(self, address, blockchain='ethereum'):
        """Get comprehensive wallet information"""
        if blockchain == 'ethereum':
            if not self.security_service.validate_address(address, 'ethereum'):
                return None
            
            balance = self.ethereum_service.get_balance(address)
            
            return {
                'address': address,
                'balance': balance,
                'blockchain': 'ethereum',
                'is_valid': True
            }
        
        return None
    
    def monitor_wallet_activity(self, address, callback=None):
        """Monitor wallet for activity (WebSocket implementation would go here)"""
        # This is a placeholder for WebSocket monitoring
        # In a real implementation, you'd use WebSocket connections to monitor
        # blockchain events in real-time
        pass
    
    def get_transaction_history(self, address, limit=50):
        """Get transaction history for an address"""
        # This would typically use a block explorer API like Etherscan
        # For now, returning placeholder data
        return []


# Common cryptocurrency contract addresses
TOKEN_CONTRACTS = {
    'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
    'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
    'DAI': '0x6B175474E89094C44Da98b954EedeAC495271d0F',
    'WETH': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
    'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599',
}