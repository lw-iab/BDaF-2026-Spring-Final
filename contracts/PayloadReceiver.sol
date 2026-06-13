// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract PayloadReceiver {
    event CalldataReceived(uint256 size);
    event BlobVerified(bytes32 indexed blobHash);

    // 1. Traditional Calldata Route (Processes data on the EVM)
    function submitViaCalldata(bytes calldata data) external {
        emit CalldataReceived(data.length);
    }

    // 2. Blob Route (Corrected for EIP-4844 / Cancun)
    function submitViaBlob() external {
        // Use the native global blobhash() function. Index 0 gets the first attached blob.
        bytes32 firstBlobHash = blobhash(0);
        
        // If no blob is attached to this transaction, blobhash returns 0x0
        require(firstBlobHash != bytes32(0), "No blob attached!");
        
        emit BlobVerified(firstBlobHash);
    }
}