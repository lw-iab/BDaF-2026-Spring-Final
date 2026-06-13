# EconBlob

An empirical framework on EIP-4844 data availability, multi-chain gas economics, and mainnet blob distribution.

## Problem Statement

Ethereum faces the blockchain trilemma: balancing **scalability**, **security**, and **decentralization**. Layer 2 (L2) rollups improve throughput by compressing transactions and submitting them to Layer 1, but they face a critical bottleneck: **up to 90% of L2 operating costs come from transaction data fees** (calldata storage on L1).

## Solution: EIP-4844 Proto-Danksharding

EIP-4844 introduces **Shard Blob Transactions** - a new transaction type that includes temporary, low-cost data storage (blobs) instead of permanent calldata. This enables:

- **Data Availability**: Proof of transaction validity without storing full data permanently
- **Economic Efficiency**: ~100x cost reduction for data (10⁻¹ Gwei/byte vs 10³ Gwei/byte for calldata)
- **Time-Limited Storage**: Blob data persists for ~18 days (sufficient for fraud proof challenges)
- **Cryptographic Security**: Uses KZG polynomial commitments for data verification

## Project Overview

This project comprehensively analyzes and compares gas fees across multiple blockchain networks including Ethereum Mainnet, Arbitrum One, Optimism, and Sepolia Testnet. It measures:

- **Calldata Costs**: Traditional transaction data costs (16 gas per byte) - permanent L1 storage
- **Blob Costs**: EIP-4844 blob data availability costs (~0.125 gas per byte) - temporary storage with KZG proofs
- **Fee Savings**: Empirical cost reduction analysis comparing blob vs calldata approaches for L2 operations
- **Mainnet Adoption**: Analysis of real blob usage patterns and economics across chains

## Features

✅ Multi-network support (Ethereum Mainnet, Arbitrum One, Optimism, Sepolia Testnet)  
✅ Calldata vs blob fee analysis with economic modeling  
✅ Data availability mechanism comparison (permanent storage vs temporary blobs)  
✅ Multiple visualization formats (fee breakdown, trend analysis, cross-network comparisons)  
✅ Flexible time period analysis (days or specific block ranges)  
✅ CSV export for further analysis  
✅ On-chain contract deployment and testing (blob submission verification)  
✅ Mainnet blob usage analytics and adoption tracking  

## Usage

### Running Fee Analysis

```bash
# Analyze past 30 days on Ethereum Mainnet (default)
python scripts/blockchain_fee_analysis.py

# Analyze different network
python scripts/blockchain_fee_analysis.py --network arbitrum

# Analyze different time period (7, 30, 90 days, etc.)
python scripts/blockchain_fee_analysis.py --days 7

# Custom output directory
python scripts/blockchain_fee_analysis.py --output ./my_analysis

# Full example: Arbitrum, last 14 days, custom output
python scripts/blockchain_fee_analysis.py --network arbitrum --days 14 --output ./arbitrum_analysis
```

### Available Networks

- `mainnet` - Ethereum Mainnet (default)
- `arbitrum` - Arbitrum One
- `optimism` - Optimism
- `sepolia` - Sepolia Testnet

### Contract Deployment & Testing

#### Sepolia Payload Analysis

Deploy contracts and test transaction costs on Sepolia:

```bash
npx hardhat run scripts/sepolia-payload-analysis.ts
```

## Output Files

The analysis tool generates:

- **fee_breakdown.png** - Pie chart of average calldata vs blob fees by data type
- **fee_trends.png** - Line graph showing fee trends over time across networks
- **gas_vs_blob_price.png** - Gas price vs blob price comparison (cost per byte analysis)
- **fee_analysis_data.csv** - Raw data export (timestamp, block number, gas prices, blob prices, costs, savings)

## Empirical Results

### Transaction Cost Analysis

| Data Size | Calldata Cost | Blob Cost | Blob Advantage |
|-----------|---------------|-----------|-----------------|
| Small (22 bytes) | 0.0000244 ETH | 0.0000314 ETH | ❌ Calldata cheaper (29% higher) |
| Medium (1 KB) | 0.0000674 ETH | 0.0000314 ETH | ✅ Blob cheaper (53% savings) |
| Large (50 KB) | 0.0021355 ETH | 0.0000307 ETH | ✅ Blob cheaper (98.6% savings) |

### Key Findings

- **Fixed Blob Padding Cost**: Small blob transactions are more expensive than calldata because blobs have a **fixed size and are padded**. Calldata scales with data, but blobs have minimum overhead regardless of payload size.
  
- **Break-Even Point**: Blobs become economically superior around **~1 KB of data**, with dramatic cost savings scaling to **98.6% reduction** for 50 KB payloads.

- **Mainnet-Only Adoption**: Blob transactions appear **exclusively on Ethereum Mainnet**. No blob transactions were detected on Layer 2 chains (Arbitrum One, Optimism), indicating current L2 solutions still rely on calldata for state commitments.

- **Adoption Rate**: Blob transactions comprise ~1.4% of Ethereum transactions, concentrated on mainnet only.

- **L2 Opportunity**: Despite zero current adoption on L2s, the economics strongly favor blob migration for Medium-to-Large payload scenarios, offering up to 98% cost reduction for rollup operators.

## Technical Architecture

### Data Availability Comparison

| Aspect | Calldata | Blob (EIP-4844) |
|--------|----------|-----------------|
| **Storage Type** | Permanent L1 state | Temporary (offchain) |
| **Availability** | Forever | ~18 days |
| **Cost/Byte** | ~10³ Gwei | ~10⁻¹ Gwei |
| **Gas Cost** | 16 gas/byte | 0.125 gas/byte |
| **Verification** | Direct EVM access | KZG commitment + point evaluation |

### Verification Mechanisms

- **Optimistic Rollups + Blob**: Fraud proof sends blob bytes to EVM for verification via point evaluation precompile
- **ZK Rollups + Blob**: Sequencer proves blob equivalence via validity proof + KZG proofs

## Project Structure

```
├── contracts/              # Solidity smart contracts
│   ├── Counter.sol         # Sample contract
│   ├── PayloadReceiver.sol # Blob submission & fee analysis
│   └── IPayloadReceiver.sol # Interface
├── scripts/               # Analysis and deployment scripts
│   ├── blockchain_fee_analysis.py   # Main fee analysis tool
│   └── sepolia-payload-analysis.ts  # Sepolia blob testing
├── test/                  # Test files
├── ignition/             # Hardhat Ignition deployment modules
├── artifacts/            # Compiled contract artifacts
├── smallData.txt         # Small payload sample (~1 KB)
├── mediumData.txt        # Medium payload sample (~10 KB)
├── largeData.txt         # Large payload sample (~100 KB)
└── types/                # TypeScript type definitions
```