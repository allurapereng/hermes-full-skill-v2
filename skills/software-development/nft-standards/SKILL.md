---
name: nft-standards
description: "Use when building ERC-721 or ERC-1155 NFT collections."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [nft, erc721, erc1155, erc2981, solidity, ipfs]
metadata:
  hermes:
    category: software-development
---

# NFT standards

## When to use

- Membuat koleksi NFT (seni, gaming, collectible) dan memilih standar: ERC-721 untuk token unik, ERC-1155 multi-edisi.
- Menerapkan metadata on-chain/off-chain, `tokenURI`, pin IPFS, atau skema `attributes` untuk marketplace.
- Menambah royalti EIP-2981, batch mint (ERC721A), whitelist Merkle, reveal placeholder, soulbound, atau `walletOfOwner`.
- **Bukan untuk:** audit keamanan kontrak penuh (pakai `smart-contract-audit-tooling` / `solidity-audit-toolchain`);
  menyusun strategi mint/airdrop (pakai skill NFT trading/mint); desain ekonomi token atau launchpad.
  Juga bukan untuk menebak alamat kontrak yang belum diverifikasi.

## Aturan tetap

- **Use OpenZeppelin**: implementasi battle-tested, jangan tulis ulang ERC-721 dari nol.
- **Pin Metadata**: IPFS + pinning service; simpan CID, jangan hanya gateway URL.
- **Implement Royalties**: EIP-2981 untuk kompatibilitas marketplace.
- **Gas Optimization**: ERC721A untuk batch mint; 1155 untuk multi-token.
- **Reveal Mechanism**: placeholder → reveal; jangan bocorkan metadata asli sebelum reveal.
- **Enumeration**: sediakan `walletOfOwner`/`tokensOfOwner` untuk marketplace.
- **Whitelist**: Merkle tree untuk whitelist hemat gas.
- Dukungan penuh 721/1155/2981 butuh `supportsInterface` yang meng-override semua basis.

## Alur kerja

1. **Tentukan kebutuhan** — unik vs multi-edisi, jumlah mint per wallet, batch, royalti (bps), reveal, soulbound.
2. **Pilih standar** — ERC-721 (unik, 1 token = 1 owner) atau ERC-1155 (id + supply, satu kontrak banyak jenis).
3. **Susun kontrak** — mulai dari OpenZeppelin; tambah `IERC2981`, Merkle whitelist, `walletOfOwner`.
4. **Metadata** — satu JSON per token di IPFS: `name`, `description`, `image` (`ipfs://CID/...`), `attributes`.
5. **Deploy & verifikasi** — compile, test mint/transfer/royalty di fork, deploy, verifikasi source di explorer.
6. **Serahkan bukti** — cetak `supportsInterface` untuk 0x80 (721), 0xd9b67a26 (1155), 0x2a55205a (2981).

## Perintah nyata

```bash
# dependensi kontrak (Foundry) / npm
forge install OpenZeppelin/openzeppelin-contracts
npm install @openzeppelin/contracts

# build + test
forge build
forge test -vv

# pin metadata ke IPFS (menyimpan CID)
ipfs add -r metadata/ && ipfs pin ls --type=recursive

# cek interface setelah deploy (721 + 2981)
cast call <NFT_ADDR> "supportsInterface(bytes4)(bool)" 0x80ac58cd --rpc-url $RPC
cast call <NFT_ADDR> "supportsInterface(bytes4)(bool)" 0x2a55205a --rpc-url $RPC
cast call <NFT_ADDR> "royaltyInfo(uint256,uint256)(address,uint256)" 1 1000000000000000000 --rpc-url $RPC

# validasi JSON metadata sebelum pin
python3 -c "import json,glob; [json.load(open(p)) for p in glob.glob('metadata/*.json')]; print('json ok')"
```

Metadata contoh:

```json
{
  "name": "NFT #1",
  "description": "Description of the NFT",
  "image": "ipfs://QmImageHash",
  "attributes": [
    {"trait_type": "Background", "value": "Blue"},
    {"trait_type": "Rarity", "value": "Legendary"},
    {"trait_type": "Power", "value": 95, "display_type": "number", "max_value": 100}
  ]
}
```

Royalti EIP-2981:

```solidity
import "@openzeppelin/contracts/interfaces/IERC2981.sol";

contract NFTWithRoyalties is ERC721, IERC2981, Ownable {
    address public royaltyRecipient;
    uint96 public royaltyFee = 500; // 5%

    constructor() ERC721("Royalty NFT", "RNFT") {
        royaltyRecipient = msg.sender;
    }

    function royaltyInfo(uint256 tokenId, uint256 salePrice)
        external view override returns (address receiver, uint256 royaltyAmount)
    {
        return (royaltyRecipient, (salePrice * royaltyFee) / 10000);
    }

    function setRoyalty(address recipient, uint96 fee) external onlyOwner {
        require(fee <= 1000, "Royalty fee too high"); // Max 10%
        royaltyRecipient = recipient;
        royaltyFee = fee;
    }

    function supportsInterface(bytes4 interfaceId)
        public view override(ERC721, IERC165) returns (bool)
    {
        return interfaceId == type(IERC2981).interfaceId ||
               super.supportsInterface(interfaceId);
    }
}
```

Soulbound (721) — perhatikan hook versi library:

```solidity
contract SoulboundToken is ERC721 {
    uint256 private nextTokenId;
    constructor() ERC721("Soulbound", "SBT") {}

    function _beforeTokenTransfer(
        address from, address to, uint256 tokenId, uint256 batchSize
    ) internal virtual override {
        require(from == address(0) || to == address(0), "Token is soulbound");
        super._beforeTokenTransfer(from, to, tokenId, batchSize);
    }

    function mint(address to) external { _safeMint(to, ++nextTokenId); }

    function burn(uint256 tokenId) external {
        require(ownerOf(tokenId) == msg.sender, "Not token owner");
        _burn(tokenId);
    }
}
```

## Jebakan

- **Hook OZ v5**: `_beforeTokenTransfer` sudah dihapus di OpenZeppelin Contracts v5; pakai `_update(from, to, tokenId)`
  dan `override`. Kode di atas cocok untuk v4; jangan tempel ke v5 tanpa menulis ulang.
- **`supportsInterface` wajib** di-override eksplisit saat mewarisi lebih dari satu basis (ERC721 + IERC2981).
- **Royalti bukan paksaan**: EIP-2981 hanya sinyal; marketplace bisa mengabaikannya. Jangan janjikan royalti pasti.
- **Metadata belum pinned**: `ipfs://` tanpa pin akan hilang; jangan pakai hanya gateway HTTP. Jangan reveal sebelum
  seluruh JSON ter-pin dan `baseURI`/`provenance` tersimpan.
- **ERC721A**: `ownerOf`/transfer bisa salah untuk mint batch; jangan pakai library yang mengandaikan ERC721
  enumerable; `_numberMinted` untuk batas per wallet.
- **Soulbound**: `from == address(0)` (mint) dan `to == address(0)` (burn) harus diizinkan, kalau tidak token
  tidak bisa di-mint/di-burn. Jangan blokir burn bila user harus bisa menghancurkan SBT-nya.
- **`totalSupply`** tidak ada di ERC-721 standar; tambahkan sendiri dengan counter, jangan mengira OZ menyediakannya.
- **`walletOfOwner`** loop bisa O(n²) dan DoS di koleksi besar; batasi atau sediakan versi berpaginasi.
- **Aset `<support-root>`** (erc721.md, metadata-uploader.py, dll.) adalah prasyarat eksternal yang TIDAK dibundel;
  jangan mengaku menjalankannya sebelum berkasnya ada. Langkah yang terdokumentasi penuh di sini tetap boleh jalan.

## Verifikasi

- `forge test` hijau untuk mint, transfer, royaltyInfo, dan revert soulbound; satu kasus salah harus revert.
- `cast call ... supportsInterface` mengembalikan `true` untuk 0x80ac58cd dan 0x2a55205a.
- `royaltyInfo(1, 1e18)` mengembalikan penerima benar dan 5% dari harga; cek batas fee >1000 revert.
- dua kali `ipfs pin ls` menunjukkan CID yang sama; JSON valid lewat `python3 -c json.load`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://eips.ethereum.org/EIPS/eip-721
- https://eips.ethereum.org/EIPS/eip-1155
- https://eips.ethereum.org/EIPS/eip-2981
- https://docs.openzeppelin.com/contracts/5.x/erc721

## Rujukan

- references/asli.md
- `<support-root>/references/erc721.md`
- `<support-root>/references/erc1155.md`
- `<support-root>/references/metadata-standards.md`
- `<support-root>/references/enumeration.md`
- `<support-root>/assets/erc721-contract.sol`
- `<support-root>/assets/erc1155-contract.sol`
- `<support-root>/assets/metadata-schema.json`
- `<support-root>/assets/metadata-uploader.py`

Berkas `<support-root>/...` di atas adalah prasyarat eksternal, bukan bagian dari katalog ini; jangan
mengaku sudah membacanya sebelum path-nya ada.
