# 区块链核心概念

## 区块链本质

分布式不可篡改的账本。每个区块包含：
- 上一区块的哈希
- 时间戳
- 交易数据
- 随机数 (Nonce)

## 共识机制

| 机制 | 代表 | 特点 |
|------|------|------|
| PoW | Bitcoin | 耗能大，安全性高 |
| PoS | Ethereum 2.0 | 节能，需质押 |
| DPoS | EOS | 委托投票，效率高 |
| PBFT | Hyperledger | 联盟链，容错 1/3 |

## 智能合约

```solidity
// Solidity 简单合约
contract SimpleStorage {
    uint256 private data;
    function set(uint256 x) public { data = x; }
    function get() public view returns (uint256) { return data; }
}
```

## 关键概念
- **去中心化**：没有单一控制方
- **不可篡改**：已确认交易无法修改
- **Gas Fee**：执行智能合约的成本
- **NFT**：非同质化代币，数字所有权
- **Layer 2**：在主链之上的扩容方案
