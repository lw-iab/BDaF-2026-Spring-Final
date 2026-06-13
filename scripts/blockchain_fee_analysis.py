"""
Blockchain Fee Analysis Tool
Analyzes transaction types and fee comparison via blob and calldata
Generates visualizations for transaction distribution and fee breakdown
"""

import os
from typing import Dict, Optional

import matplotlib.pyplot as plt
from web3 import Web3


class BlockchainFeeAnalyzer:
    """Analyze blockchain transactions including blob and calldata fees"""
    
    # Network configurations with multiple RPC endpoints for fallback
    NETWORKS = {
        'mainnet': {
            'rpc': [
                'https://eth.drpc.org',  # Primary
                'https://ethereum-rpc.publicnode.com',  # Fallback 1
                'https://rpc.ankr.com/eth',  # Fallback 2
                'https://eth.llamarpc.com',  # Fallback 3
            ],
            'name': 'Ethereum Mainnet',
        },
        'arbitrum': {
            'rpc': [
                'https://arb1.arbitrum.io/rpc',  # Primary
                'https://arbitrum-one-rpc.publicnode.com',  # Fallback 1
                'https://rpc.ankr.com/arbitrum',  # Fallback 2
            ],
            'name': 'Arbitrum One',
        },
        'optimism': {
            'rpc': [
                'https://mainnet.optimism.io',  # Primary
                'https://optimism-rpc.publicnode.com',  # Fallback 1
                'https://rpc.ankr.com/optimism',  # Fallback 2
            ],
            'name': 'Optimism Mainnet',
        },
        'sepolia': {
            'rpc': [
                'https://eth-sepolia-rpc.publicnode.com',  # Primary
                'https://rpc.ankr.com/eth_sepolia',  # Fallback 1
                'https://eth-sepolia.g.alchemy.com/v2/demo',  # Fallback 2
            ],
            'name': 'Sepolia Testnet',
        },
    }
    
    def __init__(self, network: str = 'mainnet', rpc_url: Optional[str] = None):
        """Initialize analyzer with specified network"""
        if network not in self.NETWORKS:
            raise ValueError(f"Unsupported network. Choose from: {list(self.NETWORKS.keys())}")
        
        self.network = network
        self.config = self.NETWORKS[network]
        self.network_name = self.config['name']
        
        # Try to connect with RPC endpoints
        rpc_endpoints = [rpc_url] if rpc_url else self.config['rpc']
        
        self.w3 = None
        for rpc in rpc_endpoints:
            try:
                print(f"  Attempting connection to {rpc}...")
                w3_temp = Web3(Web3.HTTPProvider(rpc, request_kwargs={'timeout': 10}))
                if w3_temp.is_connected():
                    self.w3 = w3_temp
                    print(f"✓ Connected to {self.network_name} ({rpc})")
                    break
            except Exception as e:
                print(f"  ⚠ Failed: {str(e)[:80]}")
                continue
        
        if self.w3 is None or not self.w3.is_connected():
            raise ConnectionError(
                f"Failed to connect to {self.network_name}. Tried {len(rpc_endpoints)} RPC endpoint(s).\n"
                f"Please check your internet connection or provide a custom RPC URL with --rpc flag.\n"
                f"Public RPC providers: Ankr, PublicNode, DRPC, Infura (requires API key)"
            )
    
    def analyze_blob_transactions(self, num_transactions: int = 1000, output_path: str = '.') -> Dict:
        """Analyze actual blob data and transaction types for recent transactions on mainnet"""
        # EIP-4844 constants
        BLOB_SIZE_BYTES = 131072  # 128 KB per blob
        BLOB_GAS_PER_BLOB = 131072  # Gas units per blob
        
        print(f"\n" + "="*70)
        print("🔍 ANALYZING TRANSACTIONS AND BLOB DATA ON MAINNET")
        print("="*70)
        
        if not self.w3.is_connected():
            print("❌ Not connected to network")
            return {}
        
        try:
            current_block = self.w3.eth.block_number
            start_block = max(0, current_block - 1000)  # Look back up to 1000 blocks
            
            print(f"\nScanning recent {num_transactions} transactions starting from block {start_block}...")
            
            blob_stats = {
                'total_transactions': 0,
                'total_blob_transactions': 0,
                'total_blobs': 0,
                'total_blob_bytes': 0,
                'total_blob_fees': 0,
                'total_calldata_fees': 0,
                'blocks_scanned': 0,
                'blob_transactions': [],
                'transaction_types': {
                    'legacy': 0,        # Type 0
                    'eip2930': 0,       # Type 1
                    'eip1559': 0,       # Type 2
                    'eip4844': 0,       # Type 3
                },
                'avg_blobs_per_transaction': 0,
            }
            
            # Traverse transactions in blocks until we reach num_transactions
            for block_num in range(current_block, start_block - 1, -1):
                if blob_stats['total_transactions'] >= num_transactions:
                    break
                
                try:
                    block = self.w3.eth.get_block(block_num)
                    blob_stats['blocks_scanned'] += 1
                    
                    # Get transactions for this block (in reverse order to get most recent first)
                    for tx_hash in reversed(block.get('transactions', [])):
                        if blob_stats['total_transactions'] >= num_transactions:
                            break
                        
                        try:
                            tx = self.w3.eth.get_transaction(tx_hash)
                            tx_receipt = self.w3.eth.get_transaction_receipt(tx_hash)
                            
                            blob_stats['total_transactions'] += 1
                            
                            # Determine transaction type
                            tx_type = tx.get('type', 0)
                            type_name = {0: 'legacy', 1: 'eip2930', 2: 'eip1559', 3: 'eip4844'}.get(tx_type, 'legacy')
                            
                            if type_name in blob_stats['transaction_types']:
                                blob_stats['transaction_types'][type_name] += 1
                            
                            # Calculate fees
                            gas_used = tx_receipt['gasUsed']
                            gas_price = tx.get('gasPrice', 0)
                            
                            if tx_type == 2 or tx_type == 3:  # EIP-1559 or EIP-4844
                                # For type 2/3, use effective gas price from receipt
                                effective_gas_price = tx_receipt.get('effectiveGasPrice', gas_price)
                            else:
                                effective_gas_price = gas_price
                            
                            tx_execution_fee = gas_used * effective_gas_price
                            blob_stats['total_calldata_fees'] += tx_execution_fee
                            
                            # Check if transaction has blob gas (type-3 EIP-4844 transaction)
                            if tx_type == 3 and 'blobGasUsed' in tx_receipt and tx_receipt['blobGasUsed'] and tx_receipt['blobGasUsed'] > 0:
                                blob_gas_used = tx_receipt['blobGasUsed']
                                num_blobs = blob_gas_used // BLOB_GAS_PER_BLOB
                                blob_bytes = num_blobs * BLOB_SIZE_BYTES
                                
                                # Calculate blob fee
                                blob_gas_price = tx_receipt.get('blobGasPrice', 0)
                                blob_fee = blob_gas_used * blob_gas_price
                                
                                blob_stats['total_blob_transactions'] += 1
                                blob_stats['total_blobs'] += num_blobs
                                blob_stats['total_blob_bytes'] += blob_bytes
                                blob_stats['total_blob_fees'] += blob_fee
                                
                                blob_stats['blob_transactions'].append({
                                    'block_number': block_num,
                                    'tx_hash': tx_hash.hex() if hasattr(tx_hash, 'hex') else str(tx_hash),
                                    'num_blobs': num_blobs,
                                    'blob_bytes': blob_bytes,
                                    'blob_gas_used': blob_gas_used,
                                    'blob_fee': blob_fee,
                                    'execution_fee': tx_execution_fee,
                                    'total_fee': tx_execution_fee + blob_fee,
                                    'timestamp': block['timestamp'],
                                })
                        except Exception as e:
                            continue
                    
                except Exception as e:
                    continue
            
            # Calculate averages
            if blob_stats['total_blob_transactions'] > 0:
                blob_stats['avg_blobs_per_transaction'] = blob_stats['total_blobs'] / blob_stats['total_blob_transactions']
            
            # Print results
            print(f"\n📊 TRANSACTION STATISTICS (Last {blob_stats['total_transactions']} transactions):")
            print(f"  Blocks Scanned:              {blob_stats['blocks_scanned']}")
            print(f"  Total Transactions:          {blob_stats['total_transactions']:,}")
            print(f"  Transactions by Type:")
            for tx_type, count in blob_stats['transaction_types'].items():
                pct = (count / blob_stats['total_transactions'] * 100) if blob_stats['total_transactions'] > 0 else 0
                print(f"    {tx_type.upper():15} {count:>10,} ({pct:5.2f}%)")
            
            print(f"\n💧 BLOB TRANSACTION STATISTICS:")
            print(f"  Blob Transactions:           {blob_stats['total_blob_transactions']:,}")
            print(f"  Total Blobs:                 {blob_stats['total_blobs']:,}")
            print(f"  Total Blob Data:             {blob_stats['total_blob_bytes']:,} bytes ({blob_stats['total_blob_bytes'] / (1024**2):.2f} MB)")
            print(f"  Total Blob Fees:             {blob_stats['total_blob_fees'] / 1e18:.4f} ETH")
            print(f"  Total Calldata Fees:         {blob_stats['total_calldata_fees'] / 1e18:.4f} ETH")
            print(f"  Avg Blobs per Transaction:   {blob_stats['avg_blobs_per_transaction']:.2f}")
            
            # Generate charts
            self.generate_transaction_type_chart(blob_stats, output_path)
            self.generate_fee_comparison_chart(blob_stats, output_path)
            
            if blob_stats['blob_transactions']:
                print(f"\n📜 Sample Blob Transactions (first 10):")
                for i, tx in enumerate(blob_stats['blob_transactions'][:10]):
                    total_fee_eth = tx['total_fee'] / 1e18
                    print(f"  Block {tx['block_number']}: {tx['num_blobs']} blob(s) - {tx['blob_bytes']:,} bytes - {total_fee_eth:.6f} ETH")
            else:
                print(f"\n⚠ No blob transactions found in the recent {blob_stats['total_transactions']} transactions")
            
            print("\n" + "="*70)
            return blob_stats
        
        except Exception as e:
            print(f"❌ Error analyzing transactions: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def generate_transaction_type_chart(self, blob_stats: Dict, output_path: str = '.'):
        """Generate pie chart showing transaction type distribution"""
        try:
            tx_types = blob_stats['transaction_types']
            labels = [f"{tx_type.upper()}\n({count:,})" for tx_type, count in tx_types.items()]
            sizes = list(tx_types.values())
            colors = ['#FFB6B6', '#FFD93D', '#6BCB77', '#4ECDC4']
            
            fig, ax = plt.subplots(figsize=(10, 7))
            wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
            
            ax.set_title('Transaction Type Distribution', fontsize=14, fontweight='bold')
            
            plt.tight_layout()
            output_file = os.path.join(output_path, 'transaction_types.png')
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"✓ Saved transaction types chart to {output_file}")
            plt.close()
        except Exception as e:
            print(f"⚠ Error generating transaction type chart: {e}")
    
    def generate_fee_comparison_chart(self, blob_stats: Dict, output_path: str = '.'):
        """Generate pie chart comparing blob fees vs calldata fees"""
        try:
            blob_fees = blob_stats['total_blob_fees'] / 1e18  # Convert to ETH
            calldata_fees = blob_stats['total_calldata_fees'] / 1e18  # Convert to ETH
            
            labels = [
                f'Blob Fees\n{blob_fees:.4f} ETH',
                f'Calldata Fees\n{calldata_fees:.4f} ETH'
            ]
            sizes = [blob_fees, calldata_fees]
            colors = ['#4ECDC4', '#FF6B6B']
            
            fig, ax = plt.subplots(figsize=(10, 7))
            wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
            
            total_fees = blob_fees + calldata_fees
            ax.set_title(f'Fee Comparison: Blob vs Calldata\nTotal: {total_fees:.4f} ETH', fontsize=14, fontweight='bold')
            
            plt.tight_layout()
            output_file = os.path.join(output_path, self.network, 'fee_comparison.png')
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"✓ Saved fee comparison chart to {output_file}")
            plt.close()
        except Exception as e:
            print(f"⚠ Error generating fee comparison chart: {e}")


def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Blockchain Fee Analysis Tool - Analyze transaction types and fee comparison'
    )
    parser.add_argument('--network', default='mainnet', 
                        choices=['mainnet', 'arbitrum', 'optimism', 'sepolia'],
                        help='Blockchain network (default: mainnet)')
    parser.add_argument('--transactions', type=int, default=1000,
                        help='Number of recent transactions to analyze (default: 1000)')
    parser.add_argument('--rpc', type=str, default=None,
                        help='Custom RPC URL (optional, uses defaults if not provided)')
    parser.add_argument('--output', default='.',
                        help='Output directory for charts (default: current directory)')
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output, exist_ok=True)
    
    try:
        # Initialize analyzer
        analyzer = BlockchainFeeAnalyzer(network=args.network, rpc_url=args.rpc)
        
        # Analyze blob transactions
        blob_analysis = analyzer.analyze_blob_transactions(num_transactions=args.transactions, output_path=args.output)
        
        if not blob_analysis:
            print("❌ Failed to analyze blob transactions")
            return
        
        print("\n✅ Analysis complete!")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
