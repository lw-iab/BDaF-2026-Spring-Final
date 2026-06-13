# Blockchain Fee Analysis Tool

A comprehensive Python tool to analyze calldata fees, blob fees, and fee savings across different blockchain networks over time periods.

## Features

✅ **Multi-Network Support**: Ethereum Mainnet, Arbitrum One, Optimism, Sepolia Testnet
✅ **Fee Analysis**: 
  - Calldata costs per byte (16 gas/byte)
  - Blob costs per byte (~0.125 gas/byte) 
  - Fee reduction percentage from using blobs instead of calldata

✅ **Multiple Visualizations**:
  - Fee breakdown pie chart (calldata % vs blob %)
  - Line graph of fee trends over time
  - Gas price vs blob price comparison chart

✅ **Time Period Flexibility**:
  - Analyze past N days (default: 30 days)
  - Or fetch specific number of blocks
  - Automatic block sampling for performance

## Installation

1. **Install dependencies**:
```bash
pip install -r scripts/blockchain_fee_requirements.txt
```

2. **Set environment variables (optional)**:
```bash
# For Etherscan API (if you have a key)
export ETHERSCAN_API_KEY="your_key_here"
export ARBITRUM_ETHERSCAN_KEY="your_key_here"
export OPTIMISM_ETHERSCAN_KEY="your_key_here"
```

## Usage

### Basic Usage (Analyze past 30 days on Mainnet)
```bash
python scripts/blockchain_fee_analysis.py
```

### Analyze Different Networks
```bash
# Ethereum Mainnet (default)
python scripts/blockchain_fee_analysis.py --network mainnet

# Arbitrum One
python scripts/blockchain_fee_analysis.py --network arbitrum

# Optimism
python scripts/blockchain_fee_analysis.py --network optimism

# Sepolia Testnet
python scripts/blockchain_fee_analysis.py --network sepolia
```

### Analyze Different Time Periods
```bash
# Analyze past 7 days
python scripts/blockchain_fee_analysis.py --days 7

# Analyze past 90 days
python scripts/blockchain_fee_analysis.py --days 90

# Analyze specific number of blocks (last 10,000 blocks)
python scripts/blockchain_fee_analysis.py --blocks 10000
```

### Specify Output Directory
```bash
# Save charts and data to custom directory
python scripts/blockchain_fee_analysis.py --output ./my_analysis

# Full example
python scripts/blockchain_fee_analysis.py --network arbitrum --days 14 --output ./arbitrum_analysis
```

## Output Files

The tool generates the following files:

1. **fee_breakdown.png** - Pie chart showing average calldata vs blob fee percentages
2. **fee_trends.png** - Line graph showing:
   - Calldata cost over time
   - Blob cost over time
   - Fee reduction over time
3. **gas_vs_blob_price.png** - Line chart comparing:
   - Gas price (base fee) over time
   - Blob price over time
4. **fee_analysis_data.csv** - Raw data with columns:
   - timestamp
   - block_number
   - base_fee_gwei (gas price)
   - blob_fee_gwei (blob price)
   - calldata_cost_1kb_gwei
   - blob_cost_1kb_gwei
   - fee_reduction_gwei
   - fee_reduction_percent

## Example Analysis Output

```
✓ Connected to Ethereum Mainnet
📦 Fetching blocks from Ethereum Mainnet...
Current block: 18,234,567
Fetching 216000 blocks (from block 18,018,567 to 18,234,567)
  Processed 50 blocks...
  Processed 100 blocks...
✓ Successfully fetched 300 blocks

============================================================
📊 FEE ANALYSIS STATISTICS - Ethereum Mainnet
============================================================

📈 Base Fee (Gas Price):
  Min:     2.1234 Gwei
  Max:     45.5678 Gwei
  Average: 18.9234 Gwei
  Median:  16.7890 Gwei

💧 Blob Fee (Blob Price):
  Min:     0.0123 Gwei
  Max:     1.2345 Gwei
  Average: 0.4567 Gwei
  Median:  0.3890 Gwei

💰 Calldata Cost (per 1KB):
  Min:     34.5760 Gwei
  Max:     740.6016 Gwei
  Average: 303.5744 Gwei

🔵 Blob Cost (per 1KB):
  Min:     0.0158 Gwei
  Max:     0.1589 Gwei
  Average: 0.0587 Gwei

💵 Fee Reduction (Blob vs Calldata):
  Min:     34.4560 Gwei (99.95%)
  Max:     740.4427 Gwei (99.98%)
  Average: 303.5157 Gwei (99.98%)

============================================================
✓ Saved fee breakdown chart to fee_breakdown.png
✓ Saved fee trends chart to fee_trends.png
✓ Saved gas vs blob price chart to gas_vs_blob_price.png
✓ Saved analysis data to fee_analysis_data.csv

✅ Analysis complete!
```

## How Fee Calculations Work

### Calldata Cost
- Fixed cost: **16 gas per non-zero byte** (standard EVM cost)
- Total for 1KB: `1024 bytes × 16 gas/byte × base_fee_per_gas = cost in Gwei`

### Blob Cost
- Fixed cost: **~0.125 gas per byte** (EIP-4844 blob gas cost)
- Total for 1KB: `1024 bytes × 0.125 gas/byte × blob_base_fee = cost in Gwei`

### Fee Reduction
- Savings = Calldata Cost - Blob Cost
- Savings % = (Savings / Calldata Cost) × 100
- **Typical savings: 99-99.99%** when using blobs instead of calldata

## Supported Networks & RPC Endpoints

| Network | RPC | Blob Support |
|---------|-----|--------------|
| Ethereum Mainnet | Llamarpc | ✅ Yes (Post EIP-4844) |
| Arbitrum One | Arbitrum Official | ✅ Yes |
| Optimism | Optimism Official | ✅ Yes |
| Sepolia Testnet | Alchemy Free | ✅ Yes |

## Notes

- **Performance**: The tool automatically samples blocks to fetch ~300 representative blocks from your time period for better performance
- **Blob Support**: Blob fee data is only available on networks supporting EIP-4844 (post-Dencun upgrade for Ethereum)
- **Precision**: Fee calculations use Gwei (10^-9 ETH) for readability
- **Data Format**: All timestamps are UTC

## Troubleshooting

### Connection Error
```
ConnectionError: Failed to connect to Ethereum Mainnet
```
- Check your internet connection
- RPC endpoints may be rate-limited; use a custom RPC with API key

### No Blob Data
- Older blocks may not have blob fee data
- Try analyzing more recent blocks with `--blocks 5000`

### Import Errors
```
ModuleNotFoundError: No module named 'web3'
```
- Install requirements: `pip install -r scripts/blockchain_fee_requirements.txt`

## Example Use Cases

1. **Compare networks**: Analyze same time period on Arbitrum vs Optimism
   ```bash
   python scripts/blockchain_fee_analysis.py --network arbitrum --days 30 --output ./arb
   python scripts/blockchain_fee_analysis.py --network optimism --days 30 --output ./opt
   ```

2. **Recent trends**: Get latest 7 days of fee data
   ```bash
   python scripts/blockchain_fee_analysis.py --days 7 --output ./recent
   ```

3. **Specific block count**: Analyze exactly 1000 recent blocks
   ```bash
   python scripts/blockchain_fee_analysis.py --blocks 1000
   ```

## License

MIT
