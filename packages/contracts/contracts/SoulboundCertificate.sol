// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title SoulboundCertificate (EIP-5192)
 * @notice Непередавані цифрові сертифікати академічних досягнень у мережі Polygon PoS.
 * Після емісії токен назавжди прив'язується до адреси здобувача та не може бути переданий.
 */
contract SoulboundCertificate {
    string public name = "Smart-BKT-Chain Certificate";
    string public symbol = "SBKC";

    address public immutable relayerSigner;
    uint256 private _nextTokenId = 1;

    struct CertificateData {
        string courseSlug;
        bytes32 auditDigest; // Keccak-256 дайджест навчальної сесії H_audit
        uint256 issuedAt;
    }

    mapping(uint256 => address) private _owners;
    mapping(address => uint256) private _balances;
    mapping(uint256 => CertificateData) public certificates;
    mapping(bytes32 => bool) public usedDigests;

    /// @notice Подія стандарту EIP-5192 про непередаваність токена
    event Locked(uint256 tokenId);
    event Transfer(address indexed from, address indexed to, uint256 indexed tokenId);

    constructor(address _relayerSigner) {
        require(_relayerSigner != address(0), "Invalid relayer address");
        relayerSigner = _relayerSigner;
    }

    /// @notice Перевірка статусу блокування (EIP-5192): завжди true для існуючих токенів
    function locked(uint256 tokenId) external view returns (bool) {
        require(_owners[tokenId] != address(0), "Token does not exist");
        return true;
    }

    function ownerOf(uint256 tokenId) external view returns (address) {
        address owner = _owners[tokenId];
        require(owner != address(0), "Token does not exist");
        return owner;
    }

    /**
     * @notice Емісія сертифіката на основі криптографічного дайджесту H_audit та підпису релейєра
     */
    function mintWithSignature(
        address recipient,
        string calldata courseSlug,
        bytes32 auditDigest,
        bytes calldata signature
    ) external returns (uint256 tokenId) {
        require(recipient != address(0), "Invalid recipient");
        require(!usedDigests[auditDigest], "Digest already certified");
        require(_verifyRelayerSignature(recipient, courseSlug, auditDigest, signature), "Invalid signature");

        usedDigests[auditDigest] = true;
        tokenId = _nextTokenId++;
        _owners[tokenId] = recipient;
        _balances[recipient] += 1;

        certificates[tokenId] = CertificateData({
            courseSlug: courseSlug,
            auditDigest: auditDigest,
            issuedAt: block.timestamp
        });

        emit Transfer(address(0), recipient, tokenId);
        emit Locked(tokenId);
    }

    /// @notice Заборона передачі Soulbound-токена іншим адресам
    function transferFrom(address, address, uint256) external pure {
        revert("Soulbound: transfer is prohibited by EIP-5192");
    }

    function _verifyRelayerSignature(
        address recipient,
        string calldata courseSlug,
        bytes32 auditDigest,
        bytes calldata signature
    ) internal view returns (bool) {
        if (signature.length != 65) return false;
        bytes32 messageHash = keccak256(abi.encodePacked(recipient, courseSlug, auditDigest, block.chainid));
        bytes32 ethSignedHash = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", messageHash));

        bytes32 r;
        bytes32 s;
        uint8 v;
        assembly {
            r := calldataload(signature.offset)
            s := calldataload(add(signature.offset, 32))
            v := byte(0, calldataload(add(signature.offset, 64)))
        }
        if (v < 27) v += 27;
        return ecrecover(ethSignedHash, v, r, s) == relayerSigner;
    }
}
