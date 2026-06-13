import { readFileSync } from "node:fs";
import { resolve } from "node:path";

import { artifacts, hooks } from "hardhat";
import { configVariable } from "hardhat/config";
import { createPublicClient, createWalletClient, encodeFunctionData, formatEther, http, stringToHex, toBlobs } from "viem";
import { privateKeyToAccount } from "viem/accounts";
import { sepolia } from "viem/chains";
import { resolveConfigurationVariable } from "../node_modules/hardhat/dist/src/internal/core/configuration-variables.js";

const PAYLOAD_FILES = [
  { label: "small", file: "smallData.txt" },
  { label: "medium", file: "mediumData.txt" },
  { label: "large", file: "largeData.txt" },
  { label: "extra large", file: "extraLargeData.txt" },
] as const;

function formatWei(value: bigint): string {
  return `${value.toLocaleString()} wei (${formatEther(value)} ETH)`;
}

async function loadKzg() {
  try {
    const cKzg = (await import("c-kzg")).default as any;
    const { defineKzg } = await import("viem");
    const trustedSetupPath = resolve(process.cwd(), "node_modules/viem/trusted-setups/mainnet.json");

    cKzg.loadTrustedSetup(0, trustedSetupPath);
    return defineKzg(cKzg);
  } catch {
    return null;
  }
}

const rpcUrl = await resolveConfigurationVariable(hooks, configVariable("SEPOLIA_RPC_URL")).getUrl();
const privateKey = await resolveConfigurationVariable(hooks, configVariable("SEPOLIA_PRIVATE_KEY")).getHexString();

const account = privateKeyToAccount(privateKey as `0x${string}`);
const publicClient = createPublicClient({
  chain: sepolia,
  transport: http(rpcUrl),
});
const walletClient = createWalletClient({
  account,
  chain: sepolia,
  transport: http(rpcUrl),
});
const payloadReceiverArtifact = await artifacts.readArtifact("PayloadReceiver");
const payloadReceiverAbi = (await artifacts.readArtifact("IPayloadReceiver")).abi;

const kzg = await loadKzg();
if (!kzg) {
  throw new Error(
    "Blob transaction support requires the c-kzg package. Install it before running this script.",
  );
}

console.log("Deploying PayloadReceiver on Sepolia...");
const deploymentHash = await walletClient.deployContract({
  abi: payloadReceiverArtifact.abi,
  bytecode: payloadReceiverArtifact.bytecode as `0x${string}`,
});
const deploymentReceipt = await publicClient.waitForTransactionReceipt({ hash: deploymentHash });
const receiverAddress = deploymentReceipt.contractAddress;

if (!receiverAddress) {
  throw new Error("Deployment transaction did not return a contract address.");
}

console.log("PayloadReceiver deployed at", receiverAddress);

for (const { label, file } of PAYLOAD_FILES) {
  const filePath = resolve(process.cwd(), file);
  const payload = readFileSync(filePath, "utf8");
  const payloadHex = stringToHex(payload);
  const blobs = toBlobs({ data: payloadHex });

  console.log(`\n--- Testing Payload: ${label} ---`);

  // ==========================================
  // ROUTE 1: THE HIGH-COST CALLDATA TRANSACTION
  // ==========================================
  const calldataSimulation = await publicClient.simulateContract({
    account,
    address: receiverAddress,
    abi: payloadReceiverArtifact.abi,
    functionName: "submitViaCalldata",
    args: [payloadHex], // Raw data goes directly into EVM execution
  });

  const calldataHash = await walletClient.writeContract(calldataSimulation.request);
  const calldataReceipt = await publicClient.waitForTransactionReceipt({ hash: calldataHash });
  const calldataFee = calldataReceipt.gasUsed * calldataReceipt.effectiveGasPrice;

  console.log("Calldata Gas Used:", calldataReceipt.gasUsed.toLocaleString());
  console.log("Calldata Fee:", formatWei(calldataFee));

  // ==========================================
  // ROUTE 2: THE EIP-4844 BLOB TRANSACTION
  // ==========================================
  const blobBaseFee = await publicClient.getBlobBaseFee();
  
  // Encode function call with NO data arguments
  const blobSubmitData = encodeFunctionData({
    abi: payloadReceiverArtifact.abi,
    functionName: "submitViaBlob",
  });

  const blobHash = await walletClient.sendTransaction({
    account,
    to: receiverAddress,
    data: blobSubmitData, // EVM execution data is now tiny (just the function selector)
    type: "eip4844",
    blobs,                // The actual payload travels strictly in the cheap blob lane
    kzg,
    maxFeePerBlobGas: blobBaseFee * 2n,
  });

  const blobReceipt = await publicClient.waitForTransactionReceipt({ hash: blobHash });
  const blobExecutionFee = blobReceipt.gasUsed * blobReceipt.effectiveGasPrice;
  const blobDataFee = blobReceipt.blobGasUsed && blobReceipt.blobGasPrice
    ? blobReceipt.blobGasUsed * blobReceipt.blobGasPrice
    : 0n;

  console.log("Blob EVM Gas Used:", blobReceipt.gasUsed.toLocaleString());
  console.log("Blob Execution Fee:", formatWei(blobExecutionFee));
  console.log("Blob Data (Sidecar) Fee:", formatWei(blobDataFee));
  console.log("Total Blob Fee:", formatWei(blobExecutionFee + blobDataFee));
}