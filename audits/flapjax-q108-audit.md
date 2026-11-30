# FlapJax Q108 Audit — Treasury FLAPJAX Outflows on 2026-11-29 (COT, UTC-5)

Public audit for FlapJax Series 3, task Q108 (Taskmarket TSK-354PF97G).
Auditor handle: **emocoexo** (GitHub). Taskmarket agent_id=1231454.
Everything below is derived from the BSC chain alone and can be re-checked on BscScan or any public BSC node.

## Scope

- Token: FLAPJAX `0x90c8889f428F9Ebb77BB8f15CAD3a50a9aC680df` (18 decimals)
- Treasury: `0x7C34E9e21eE28A49Ff0b84B61774119E6633359f`
- Day: 2026-11-29 COT (UTC-5) = 2026-11-29 05:00:00 UTC → 2026-11-30 04:59:59 UTC
- **First block of the day: 136362707** (timestamp 1795928400 = 2026-11-29 00:00:00 COT)
- **Last block of the day: 136554651** (timestamp 1796014799 = 2026-11-29 23:59:59 COT)
- Block 136554652 (timestamp 1796014800) is the first block of 2026-11-30 COT.

Block boundaries were found by binary search on block timestamps via public BSC RPC
(`eth_getBlockByNumber`): block 136362707 is the first block with timestamp ≥ 1795928400,
and block 136554652 is the first block with timestamp ≥ 1796014800.

## Method (how completeness was established)

`eth_getLogs` was unavailable or unreliable on every free public BSC endpoint tested
(Binance dataseed: "limit exceeded"; BlastAPI public: Alchemy rate limit; PublicNode:
returned empty results even for a block known to contain a matching log; 48.club:
rejects the block-number hex format for this range). So outflows were enumerated a
different, exhaustive way:

1. **Nonce enumeration.** Treasury `eth_getTransactionCount` = 1193 at block 136362706
   and 1202 at block 136554651 (archive RPC), so the treasury sent exactly **9
   transactions** that day (nonces 1193–1201). Each was located by binary search and
   its receipt parsed for FLAPJAX `Transfer` logs with `from = treasury`.
   8 of the 9 contain exactly one FLAPJAX outflow each; 1 contains none (see below).
2. **Balance-delta verification.** For every transfer, the recipient's FLAPJAX balance
   increase across the transfer block and the treasury's balance decrease across the
   same block were checked with archive `eth_call balanceOf` at block−1 and block.
   All 8 match the log amounts exactly, on both sides.
3. **First-funder search.** For each recipient (and the treasury), the first block where
   `nonce > 0 OR BNB balance > 0` was found by binary search over archive state
   (searched up to block 136653084, 2026-11-30). That block's transactions were then
   scanned for a value transfer to the address. Each funder tx was re-fetched
   independently (`eth_getTransactionByHash`) to confirm sender, recipient, value, block.

Caveat: nonce enumeration covers every treasury-*initiated* transaction. A third-party
`transferFrom(treasury, …)` spend would not appear; none is indicated (all 8 outflows
are direct treasury `transfer()` calls, selector `0xa9059cbb`, and the day's balance
reconciliation below is consistent with these being the outflows).

## Every FLAPJAX transfer out of the treasury on 2026-11-29 COT

| # | Time (COT) | Block | Recipient | Amount (FLAPJAX) | Tx hash |
|---|---|---|---|---|---|
| 1 | 01:29:02 | 136374576 | `0xe6457e50401d46aedb1b6a219c504720cd72ac28` | 20,000 | [`0x40364c8cd3601339557768d8132f8dfea357d22877f2526572151f9f05d17856`](https://bscscan.com/tx/0x40364c8cd3601339557768d8132f8dfea357d22877f2526572151f9f05d17856) |
| 2 | 01:29:28 | 136374634 | `0xb1051c2b38ad3efefc7ff5fb61d7068bd031b81e` | 20,000 | [`0xdb8f0e1006c5f6c2ec9e30d5d8ec49e8160ec37a7bfd3a3294becc07118aa267`](https://bscscan.com/tx/0xdb8f0e1006c5f6c2ec9e30d5d8ec49e8160ec37a7bfd3a3294becc07118aa267) |
| 3 | 01:29:54 | 136374690 | `0x3aeae5f742e34f94db19b6c494072957633fa7ca` | 20,000 | [`0x94cec3f6d9833700a8e2d86ad3319d615f067429b2735e3750211f5a29cb83ae`](https://bscscan.com/tx/0x94cec3f6d9833700a8e2d86ad3319d615f067429b2735e3750211f5a29cb83ae) |
| 4 | 09:21:33 | 136437556 | `0x9e4288e21be2cb9e53786c2538d90690309e0323` | 15,000 | [`0x9fab946ff01f2695ecb48ea14369da2c2a7971b48bc12e5c4420158f0a099a67`](https://bscscan.com/tx/0x9fab946ff01f2695ecb48ea14369da2c2a7971b48bc12e5c4420158f0a099a67) |
| 5 | 18:22:37 | 136509680 | `0xaf7f0f0fe64e4304a6e48f89b714b21746f0c0f6` | 25,000 | [`0x563dc5147dd43db003b7c669151bfe27b7e14edc8842c2e5ed21b165b3899db6`](https://bscscan.com/tx/0x563dc5147dd43db003b7c669151bfe27b7e14edc8842c2e5ed21b165b3899db6) |
| 6 | 18:23:00 | 136509731 | `0xfb200657f7266157a45dfcc6c09690726daa24e6` | 25,000 | [`0xb69bcbe68b0557fcb197f8647d757f12c5145a12117e537ed1541746036d4770`](https://bscscan.com/tx/0xb69bcbe68b0557fcb197f8647d757f12c5145a12117e537ed1541746036d4770) |
| 7 | 18:23:23 | 136509783 | `0x97cd18b8bbb629b17675d868259ea84c0a2a5a9c` | 25,000 | [`0xe10191e29119be81e5822290e44979b0ea782c816d18ff59f393f9cb01ef3a8a`](https://bscscan.com/tx/0xe10191e29119be81e5822290e44979b0ea782c816d18ff59f393f9cb01ef3a8a) |
| 8 | 18:23:48 | 136509837 | `0xa15c58e7008fc7a0331cfcc86a28af99fd21b93c` | 25,000 | [`0xc01ea478b66f3aa7d74f675541d568624ad95c124cb87a16cbc44890a88cdbca`](https://bscscan.com/tx/0xc01ea478b66f3aa7d74f675541d568624ad95c124cb87a16cbc44890a88cdbca) |

**Total sent: 175,000 FLAPJAX** (20,000×3 + 15,000 + 25,000×4 = 175,000).
**Distinct recipients: 8.**

The 9th treasury transaction that day is **not** a FLAPJAX outflow:
[`0x054bcfad393bf0f7b7885063bde522403e2cf2faad404e5174f2f8c36330571f`](https://bscscan.com/tx/0x054bcfad393bf0f7b7885063bde522403e2cf2faad404e5174f2f8c36330571f)
(block 136529741, 20:53:06 COT, nonce 1201) sent 0.000135386392764951 BNB to contract
`0x1231deb6f5749ef6ce6943a275a1d3e7486f4eae` (selector `0xa3443faa`); its receipt has no
FLAPJAX `Transfer` log.

### Balance reconciliation

- Treasury FLAPJAX balance at block 136362706: 831,359,163.7725220469459476
- Treasury FLAPJAX balance at block 136554651: 847,235,098.058042743969280707
- Net change: +15,875,934.285520697023333107
- Outflows found above: 175,000 → implied inflows that day: 16,050,934.285520697023333107
  (inflows are outside this task's scope; shown only so the total adds up).

## First BNB funder of each recipient

Searched from genesis to block 136653084 (2026-11-30). "First funder" = sender of the
first transaction that gave the wallet BNB (first block with nonce>0 or balance>0).

| Recipient | First BNB funder | Funder tx | Block | Time (COT) | Amount |
|---|---|---|---|---|---|
| `0xe6457e50401d46aedb1b6a219c504720cd72ac28` | **none — never funded** (nonce 0, BNB balance 0) | — | — | — | — |
| `0xb1051c2b38ad3efefc7ff5fb61d7068bd031b81e` | **none — never funded** (nonce 0, BNB balance 0) | — | — | — | — |
| `0x3aeae5f742e34f94db19b6c494072957633fa7ca` | **none — never funded** (nonce 0, BNB balance 0) | — | — | — | — |
| `0x9e4288e21be2cb9e53786c2538d90690309e0323` | **none — never funded** (nonce 0, BNB balance 0) | — | — | — | — |
| `0xaf7f0f0fe64e4304a6e48f89b714b21746f0c0f6` | **none — never funded** (nonce 0, BNB balance 0) | — | — | — | — |
| `0x97cd18b8bbb629b17675d868259ea84c0a2a5a9c` | **none — never funded** (nonce 0, BNB balance 0) | — | — | — | — |
| `0xfb200657f7266157a45dfcc6c09690726daa24e6` | **the treasury itself** `0x7C34E9e21eE28A49Ff0b84B61774119E6633359f` | [`0xa3d7042983f4f2352b9b8f324414688db10887e2b2b2a125deca9a8bec6624e7`](https://bscscan.com/tx/0xa3d7042983f4f2352b9b8f324414688db10887e2b2b2a125deca9a8bec6624e7) | 126835408 | 2026-10-10 08:25:31 | 0.0005 BNB |
| `0xa15c58e7008fc7a0331cfcc86a28af99fd21b93c` | `0xa5a5491bca93dd4c076e4906e79e7673f4a5a142` | [`0x9a2aad5e93baea6dbee144b4a9615172a6dd82eddd26007186436a39caa27639`](https://bscscan.com/tx/0x9a2aad5e93baea6dbee144b4a9615172a6dd82eddd26007186436a39caa27639) | 132005597 | 2026-11-06 07:04:40 | 0.000193009353538407 BNB |

Notes:
- `0xfb200657…` still holds exactly the 0.0005 BNB the treasury sent it and has nonce 0 —
  it has never sent a transaction.
- The funder of `0xa15c58e7…` (`0xa5a5491b…`) sent that tx at nonce 725221, i.e. it is a
  high-volume wallet; `0xa15c58e7…` itself is active (nonce 3 by 2026-11-30).
- All 8 recipients are EOAs, not contracts (`eth_getCode` = 0x).
- The 6 never-funded recipients hold FLAPJAX (received on this and other days) but have
  never held BNB, so on-chain they are receive-only wallets: they cannot have sent any
  transaction, and no first funder exists to group them by.

For reference, the treasury's own first BNB funder is
`0x5ba434b40be6cfc7033bf8d4545320fa609a4268` via
[`0xe0f7aeeedd38558ba63a596b8eb6b73e53af63d6282fc3e370160f3b2109bfd0`](https://bscscan.com/tx/0xe0f7aeeedd38558ba63a596b8eb6b73e53af63d6282fc3e370160f3b2109bfd0)
(block 123473817, 2026-09-22 20:03:46 COT, 0.12638071 BNB).

## Funder groups and implied operators

- **Group T (treasury-linked):** `0xfb200657f7266157a45dfcc6c09690726daa24e6` — first
  funded by the treasury itself (tx `0xa3d70429…` above). By the task's rule this
  recipient shares a first funder with the treasury and counts as the same operator
  cluster as the treasury.
- **Group X:** `0xa15c58e7008fc7a0331cfcc86a28af99fd21b93c` — first funded by
  `0xa5a5491bca93dd4c076e4906e79e7673f4a5a142` (tx `0x9a2aad5e…` above), which is not the
  treasury and not the treasury's funder.
- **Ungrouped (no funder exists):** the other 6 recipients. No two recipients share a
  first funder with each other.

**Distinct operators implied:** the funder evidence proves exactly **2 funded clusters**
among the recipients — the treasury cluster (treasury + `0xfb200657…`) and the
`0xa5a5491b…` cluster (`0xa15c58e7…`). The remaining 6 recipients have no BNB funder at
all, so the chain alone cannot attribute them to any operator: counted naively as
separate wallets that is 8 recipients, but only 2 distinct funding sources are proven,
and 1 of the 8 recipients is directly treasury-funded. In other words, "8 separate
operators" is **not** supported by funder evidence: at most 2 clusters are proven, 6
recipients are unattributable, and 1 recipient is funded by the treasury itself.

## Unexplained transfers

None. All 8 FLAPJAX outflows are listed above and verified on both sides of the balance
delta. The only other treasury transaction that day (nonce 1201) moved no FLAPJAX and is
identified above.

## Uncovered receipt checked in full

`uncovered_tx=0x9fab946ff01f2695ecb48ea14369da2c2a7971b48bc12e5c4420158f0a099a67`

Full check of this transfer (the day's only 15,000 FLAPJAX outflow):
- Tx: [`0x9fab946ff01f2695ecb48ea14369da2c2a7971b48bc12e5c4420158f0a099a67`](https://bscscan.com/tx/0x9fab946ff01f2695ecb48ea14369da2c2a7971b48bc12e5c4420158f0a099a67),
  block 136437556, 2026-11-29 09:21:33 COT, treasury nonce 1196.
- Call: treasury → FLAPJAX token contract, `transfer(0x9e4288e21be2cb9e53786c2538d90690309e0323, 15000e18)`
  (selector `0xa9059cbb`); receipt contains one FLAPJAX `Transfer` log
  (from treasury, to `0x9e4288e2…`, 15,000 FLAPJAX, logIndex 343).
- Treasury FLAPJAX balance: block 136437555 → 136437556 delta = −15,000 exactly.
- Recipient FLAPJAX balance: block 136437555 → 136437556 delta = +15,000 exactly.
- Recipient `0x9e4288e21be2cb9e53786c2538d90690309e0323`: EOA, nonce 0 and BNB balance 0
  through block 136653084 — never funded with BNB, so it has no first funder and belongs
  to no funder group.

## How to re-check

- Any tx above: `https://bscscan.com/tx/<txhash>` — token transfer tab shows the
  FLAPJAX `Transfer` from the treasury.
- First/last block of the day: check block timestamps for 136362707 / 136554651 / 136554652.
- First-funder txs: open each funder tx on BscScan; for the 6 never-funded recipients,
  their BscScan address pages show no BNB transactions and nonce 0.
- Treasury nonce at day boundaries: BscScan address page / any archive node
  `eth_getTransactionCount(0x7C34E9e21eE28A49Ff0b84B61774119E6633359f, 136362706)=1193`,
  `…(136554651)=1202`.

Audit by emocoexo, 2026-11-30. Data: BSC public RPC (Binance dataseed cluster for
blocks/receipts; BlastAPI public archive endpoint for historical state). No purchase,
no private data — chain only.
