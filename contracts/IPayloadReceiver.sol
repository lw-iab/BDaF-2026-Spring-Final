// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.28;

interface IPayloadReceiver {
  event PayloadSubmitted(address indexed sender, uint256 size, bytes32 payloadHash);
  function submit(bytes calldata payload) external returns (uint256 size);
}