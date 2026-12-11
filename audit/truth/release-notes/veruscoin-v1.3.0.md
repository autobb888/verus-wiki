<!-- Verbatim release notes. Source: https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0  Published: 2026-12-02T03:32:43Z  Retrieved: 2026-12-11 -->

# Announcing Verus v1.3 -  MANDATORY AND CRITICAL SECURITY, BRIDGE RESTORATION AND RECOVERY, ROBUSTNESS, PERFORMANCE, AND HASH ALGORITHM UPDATE FOR VERUS AND ALL PBaaS CHAINS
UPDATE NODES TO v1.3 OR GREATER AS SOON AS POSSIBLE TO REMAIN CONNECTED TO THE VERUS NETWORK OR ANY PBAAS CHAIN - ACTIVATION AND BEGINNING OF RESTORATION WILL OCCUR ON ALL CHAINS FRIDAY, DECEMBER 4TH, 2026 AT 7:00 PM UTC, YOU MUST BE UPGRADED BY THEN TO STAY CONNECTED TO THE CHAIN BEING RESTORED AND RECOVERED. NOTIFICATION ORACLES WILL BE USED TO PAUSE NODES NOT UPGRADED TO EASE THE UPGRADE PROCESS AT A LATER DATE

All of us in the community are ready for some better days, so let this be that new beginning.

After five and a half months of the most intense work that most of us, myself included, have ever experienced, we are now ready to release the provable Verus protocol in a version that we believe can stand up to the latest in AI hacking capabilities. Over this time, we have developed internally, with people across the Verus community and beyond, the best tools and groups we know of to audit, attack, stress, and discover issues in Verus PBaaS or any connected blockchain networks with full coverage analysis and depth. Verus v1.3 has been subject to full-coverage, repeated audits, AI red-teaming runs, protocol and algorithm analysis, penetration analysis by state level hackers, performance analysis, and scrutiny at all levels with either human or collaborative + fully human reviewed fixing of every release-related issue found, many of which led also into performance, as the work went on,

## Security
The most important goal and primary focus of this release was to analyze, audit, penetration test, fuzz, and secure all aspects of the protocol against any known form of attack. To do this, we underwent the most exhaustive, security focused process I’ve ever been part of to secure systems, and I’ve been part of quite a few in the past. This involved deep contribution by all core members and significant donation and contribution to enable this by Consilience and Valu. Without their help, many of us would not have been able to do this much work for this long for the community, and we hope that over time, as the system grows, we can see broader community donations to match as well.

We have had help from all core community members and many contributing with a focus on security, people who have built their own tools and frameworks, at least one of the world’s better state level hackers, others who cannot be certified, and core community contributor harnesses with the most advanced AI models used by a number of us who are now approved for cyber security use of the latest available AI models.

From everything we have built, including testing frameworks, fuzzing harnesses, and other AI-based tools and processes, as well as how the best hackers have fit into the process, we expect to continue AI-based testing and auditing indefinitely, both for existing and new code, and with the best available models into the foreseeable future. Verus v1.3 carries the results of a massive amount of security and hardening work that reached way beyond the bounds of what we expected when we started the process. As models we worked with became more advanced in analysis and attacks, as well as seeing what some of the best hackers could do with performance issues, key performance metrics and validation times also became potential areas of vulnerability as well.

In all cases, our focus for this release has been to secure all aspects of the core protocol to enable the upgraded DeFi cleanup processes, the ability to accept a parameter to vote for the contract upgrades, and the ability to activate full DeFi with support for the latest PBaaS protocol and hardening. While this version is the one we consider mandatory for security, the new hash algorithm on Friday, and all protocol updates, there may be one more critical, non-mandatory release before DeFi is fully re-enabled that includes the hash of the Ethereum contracts to be upgraded. We expect nodes running this release to be able to follow correctly and securely when DeFi is enabled.

## Robustness
Security and robustness go hand in hand. Throughout this process, we have hardened and tightened code and libraries across the system. The searching, audits, and AI red-teaming and fuzzing searched for every edge case it could find that was reachable by an adversary and might cause unexpected or unstable behavior, including a crash. All known causes of any of those behaviors in any reachable part of the system and P2P network have been addressed.

## DeFi Advances
As part of this hardening, the core DeFi performance and curve accuracy was improved, closing a gap between the conversion price and via price through a new iterative conversion that recalculates until they are the same. The gap was not an error in the prior algorithm, but it was an accepted difference that could only be closed by iteration. Luckily, the new implementation, active after the cleanup window opens, is highly optimized and fast enough to allow new currency definitions after the cleanup window closes to have 20 reserve currencies each vs. the prior PBaaS limit of 10.

## Block Hash Algorithm
As many have noticed and we have analyzed as well, someone has found a fast path through the Verus 2.2 hash algorithm that they have been exploiting by breaking their PoW operations into stages. The new algorithm in this version is implemented in CC miner and other public miners. We have also made the algorithm available to pool software and in the published JavaScript libraries. Any blocks made from FRIDAY, DECEMBER 4TH, 2026 AT 7:00 PM UTC will need to conform to the new hash algorithm.

## Verus Ethereum Bridge Contract Update
While Verus v1.3 does not include the specific hash required to vote for the bridge contract upgrade, it is capable of doing so when the contracts, which have also undergone the same process, are compiled with the latest report numbers for cleanup operations on the network. When the contracts are ready for upgrade and the hash is known, which we expect imminently, we will either make an announcement of how you can vote for the new contract upgrade, release a minor update, or both. For now, all CLI users should update to the newest Verus

---

# General VerusId, Verus DeFi, and Public Blockchains as a Service (PBaaS) Capabilities
- On-chain Self Sovereign, Provable Identities, NFTs, and Individual or Organizational Profiles
- On-chain Launches of Token, Centralized Currency, and Liquidity Basket AMMs
- On-chain Launches and Merge Mining of Independent, Connected, Interoperable Blockchains without Programming

## Verus ID and NFT Marketplace
Buy and sell VerusIDs on-chain, advertising your offer directly to the owner of an ID or NFT, or posting the sale of your NFT on the worldwide blockchain for all the world to see. Execute transactions in a completely decentralized way. Pay or offer to pay from a transparent or zero-knowledge private address, still auditable by you. Accept payment to either as well, and best of all, execute your transactions directly, peer-to-peer without any intermediary necessary. Don’t worry the on-chain model still makes room for owners to select and share proceeds with value added agents, marketing organizations, or other participants in a new economy of provable digital ownership. It’s the next step in the evolution of VerusID, the most powerful self-sovereign identity and secure storage model for funds in the digital world.

## Verus Vault
With Verus Vault you can now protect funds on a VerusID, even from theft of a private key! If you lock your VerusID with Vault you cannot spend funds from that identity at all until it is again unlocked. While locked, you can still stake those same funds on the Verus network and earn by doing so. Of course, you can also still receive funds.

IT IS IMPORTANT TO NOTE THAT ENABLING REVOCATION, RECOVERY, AND ALL VERUS VAULT CAPABILITIES REQUIRE YOU TO HAVE ONE PRIMARY IDENTITY, AND AT LEAST ONE REVOCATION/RECOVERY ID CONFIGURED.

A locked VerusID can always be revoked and recovered by its revocation and recovery authority identities, which circumvents the lock. At the same time, anyone with only the primary keys, even a multisig of primary keys must first unlock, then wait for the predetermined unlock time before they can spend or access funds. This gives you, or maybe a company that specializes in watching the blockchain to whom you've assigned the revocation ID to revoke and recover whenever an unauthorized unlock occurs. That means that like a bank, setting a 24 hour unlock delay on your locked IDs actually provides the first decentralized solution to the infamous 5 dollar wrench attack.

In addition to a new level of blockchain protection and decentralized funds recovery, Verus Vault provides the same security for your IDs and NFTs as well as time locks for other purposes, such as vesting schedules, trusts, and inheritance. With Verus Vault, you can now protect and recover your funds, preserving all your assets and generational blockchain wealth from common forms of crypto loss or theft, no bank required.

## New Verus Multicurrency, Multichain, DeFi Enabled Testnet
Use an easy GUI for basic operations or the command line for more advanced functions. Without any programming, you can now create new identities, currencies, liquidity pools, and blockchains for your business, your government, your projects, a worthy cause, your family, or your next decentralized application suite. Send currencies worldwide on the same chain, or across blockchains with ease. Even convert currencies to others on the network without an exchange by sending to yourself and converting along the way.

The new Verus testnet is a full-featured, intrinsically decentralized multi-chain blockchain platform with an unlimited number of identities, currencies, liquidity pools, and blockchains. It is accessible from the released versions of Verus Desktop and Verus CLI wallets, and it is the beginning of a new age in crypto. There are so many things you can do with Verus that you cannot with any other cryptocurrency platform, and you can try them all today.

As Verus PBaaS offers completely new capabilities that go beyond today’s decentralized platforms in many fundamental ways, the worldwide Verus community put its energy into creation, rather than convincing everyone that its capabilities are possible. Members across the Verus worldwide community have worked hard to make this all possible, and we are more than excited that you can now experience it firsthand. If you have an interest in the future of crypto, you owe it to yourself to learn about Verus, an unlimited scale, decentralized future with truth and privacy for all.

The Verus testnet, available in the Verus Desktop or cli wallets as the VRSCTEST coin, has the following capabilities, which to our knowledge are unique in crypto today.

### Self sovereign, revocable, recoverable identities (currently on mainnet) VerusID
- Enables permissionless registration of friendly name strong identities and funds addresses that are simultaneously fully self-sovereign, revocable, and recoverable.
### Staking-capable time locking and theft prevention (Verus Vault)
- Enables identities to be locked, preventing any funds under their control from being spent while locked, but still allowing seamless staking of funds. When locked, a user specifies an unlock delay, typically long enough to notice when someone who might have compromised a user’s keys would have to unlock the ID before spending. The only way to circumvent the unlock delay is to revoke and recover an ID. Users may also choose to create and use fresh private keys when unlocking an ID as well. This enables virtually theft proof workflow and a solution to inheritance, trusts, vesting schedules, the 5$ wrench attack, and identity theft. IDs may be used as friendly name cryptocurrency addresses for all currencies on all Verus PBaaS blockchains in the Verus network. The VerusID protocol is a protocol, which can also be implemented on non-Verus systems.
### Multi-currency, user created, decentralized tokens, and merge-mineable, interoperable blockchains without programming
- Enables any user with an ID to create their own token currency or even full fledged, multi-currency, ID-issuing 50% POW/50% POS, 51% hash attack resistant blockchain that can send and receive from the Verus chain which launched it. All PBaaS chains run from the same daemon, and projects may choose to join the worldwide Verus community in improving the daemon. In doing so, they will start with a complete, multi-currency, ID-capable blockchain with DeFi capabilities that is merge-mineable and stakeable with other blockchains in the Verus network.
### Consensus integrated DeFi liquidity pools and fractional currency baskets
- Any ID owner may define Verus DeFi fractional basket currencies with one or more asset currencies backing the liquidity pool at a fractional percentage ranging from 5% to 100% backing. The Verus DeFi protocol ensures that all currency conversions that use a particular liquidity pool and are mined into one block are solved and priced simultaneously, addressing the problems of miner extracted value (MEV) and front-running, while providing fee-based DeFi integrated incentives to miners and stakers, ensuring smooth consensus operation and fee conversion capabilities by integrating DeFi liquidity pools directly into the consensus and cross-chain bridge protocols.
### Simultaneous blockchain and blockchain liquidity pool launches
- Launch of a world class, worldwide, merge-mineable blockchain along with a fully decentralized or centralized “bridge” converter liquidity pool as part of defining a new blockchain. Bridge converter currencies have the same flexibility as other fractional 100% asset backed or partially asset backed currencies, but is bound to the launch of the new blockchain, runs on the new blockchain, and all fees generated via cross chain fee conversions or general use of the liquidity pool are earned on the new blockchain with no rent going back to the Verus blockchain, only seamless connectivity.
### Blockchain-based, crowdfunding currency launches with minimum participation or automatic refunds, including for dual launches (blockchain and bridge)
- Set required minimum levels of worldwide participation in your preferred currencies on chain. If by the start time of your blockchain, minimums are not met, all participants will automatically get a refund of all of their pre-conversions, less the network fees. The launch options also provide for maximum participation in one or more currencies, pre-launch discounts, price neutral pre-allocations to select IDs that increase the fractional reserve ratio to issue currencies, similarly price neutral carve-outs of proceeds, and pre-launch discounts for early participants. Using VerusIDs, launches can also include vesting schedules in the pre-allocations as well.
### An interoperable, multichain network for new use cases and unlimited scale
- The Verus multi-currency, multi-chain network allows the creation of an unlimited number of interoperable blockchains in the Verus network. Notary IDs, specified at chain definition, provide decentralized blockchain-specific bridge confirmation, enabling public blockchains available to the world for merge mining and staking, as well as private, internal blockchains, which are easy to setup with easy bridging of public currencies into an organization and onto their internal private network and back, with all features and currencies of the public chain but none of the access. There is no limit on the number of blockchains that may continuously operate and interoperate on the Verus network. While there is some overhead for cross notarization, the model for the Verus blockchain network is fractal, enabling an unlimited number of simultaneously operating, interoperable blockchains.
## Locking and Unlocking IDs
- **Time Lock:**
  The unlockatblock parameter defines the unlock height of the identity.
```
verus -chain=VRSCTEST setidentitytimelock "id@" '{"unlockatblock": <Unlock block height>}'
```
- **Time Delay:**
  The setunlockdelay parameter defines how many blocks to delay an ID's unlock when the flags are set back to an unlocked state.
```
verus -chain=VRSCTEST setidentitytimelock "id@" '{"setunlockdelay": <Unlock block delay>}'
```
- Revoking an identity will clear its locked status, regardless of time delay or unlock height.
- A locked identity cannot revoke itself.
## Conversion Queries
The `getcurrencyconverters` API retrieves all currencies that have at least 1000 VRSC in reserve, are greater than 10% VRSC reserve ratio, and have all listed currencies as reserves
- **E.g. BTC ETH:**
```
verus -chain=VRSCTEST getcurrencyconverters btc eth
```
Will return all currencies that have btc/eth markets at or above the liquidity threshold.


## Sending and Converting Currency
**Warning: All testnet coins/currencies have no value and will disappear whenever VRSCTEST is reset**

The `sendcurrency` API can be used to send and convert funds.
- **Sending VRSCTEST from a single address (bob@) to a single recipient (alice@):**
```
verus -chain=VRSCTEST sendcurrency "bob@" '[{"currency":"vrsctest","address":"alice@","amount":10}]'
```
- **Sending VRSCTEST from all private wallet funds to two recipients with friendly-name z-addresses (alice@:private and bob@:private):**
```
verus -chain=VRSCTEST sendcurrency "*Z" '[{"currency":"vrsctest","address":"alice@:private","amount":10},{"currency":"VRSCTEST","address":"bob@:private","amount":10}]'
```
- **Converting VRSCTEST to a fractional basket currency, VRSC-BTC using IDs as a funding source:**
```
verus -chain=VRSCTEST sendcurrency "*i" '[{"address":"bob@","amount":10, "convertto":"VRSC-BTC"}]'
```
- **Converting VRSCTEST to another reserve, BTC through a fractional currency, VRSC-BTC:**
```
verus -chain=VRSCTEST sendcurrency "*" '[{"address":"bob@","amount":10, "convertto":"BTC","via":"VRSC-BTC"}]'
```
- **Preconverting to new currency, NEWCOIN, before it is active:**
```
verus -chain=VRSCTEST sendcurrency "*" '[{"address":"alice@","amount":10, "convertto":"NEWCOIN", "preconvert":true, "refundto":"alice@"}]'
```
- **Sending VRSCTEST cross-chain to PBaaSChain:**
```
verus -chain=VRSCTEST sendcurrency "*" '[{"address":"RXLYm4J6qi7yam9zXtkEkRwbvCrnWKGZuv","amount":10, "exportto":"Bridge.PBaaSChain"}]'
```
- **Converting VRSCTEST cross-chain to PBaaSChain:**
```
verus -chain=VRSCTEST sendcurrency "*" '[{"address":"RXLYm4J6qi7yam9zXtkEkRwbvCrnWKGZuv","amount":10, "convertto":"PBaaSChain","exportto":"Bridge.PBaaSChain","via":"Bridge.PBaaSChain"}]'
```
- **Converting PBaaSChain to VRSCTEST:**
```
verus -chain=PBaaSChain sendcurrency "*" '[{"address":"RXLYm4J6qi7yam9zXtkEkRwbvCrnWKGZuv","amount":10, "convertto":"VRSCTEST","exportto":"VRSCTEST","via":"Bridge.PBaaSChain"}]'
```
## Defining a Currency
### Currency Options
```
OPTION_FRACTIONAL = 1                  // allows reserve conversion using base calculations when set
OPTION_ID_ISSUANCE = 2                 // clear is permissionless, if set, IDs may only be created by controlling ID
OPTION_ID_STAKING = 4                  // all IDs on chain stake equally, rather than value-based staking
OPTION_ID_REFERRALS = 8                // if set, this chain supports referrals
OPTION_ID_REFERRALREQUIRED = 16        // if set, this chain requires referrals
OPTION_TOKEN = 32                      // if set, this is a token, not a native currency
OPTION_SINGLECURRENCY = 64             // for PBaaS chains or gateways to potentially restrict to single currency
OPTION_GATEWAY = 128                   // if set, this routes external currencies
OPTION_PBAAS = 256                     // this is a PBaaS chain definition
OPTION_GATEWAY_CONVERTER = 512         // this means that for a specific PBaaS gateway, this is the default converter and will publish prices
OPTION_GATEWAY_NAMECONTROLLER = 1024   // when not set on a gateway, top level ID and currency registration happen on launch chain 
OPTION_NFT_TOKEN = 2048                // single satoshi NFT token, tokenizes control over the root ID
```

To create a currency of a specific name, you need an ID of the same name. The controller of this ID is the only one who can create a currency of that name, and they can only do so once.
So, let's hypothetically assume I have 3 IDs, one named gold@, one named mycoin@, and one named mike@. I would like to have one currency, gold@,
that I somehow launch in a way that maps it in a way that can be widely trusted to a specific, auditable store of gold.
I also would like to launch a token called mycoin@, which is something like a Kickstarter, where a business, "my", offers to attribute the coins some utility or product value if the purchase exceeds a certain level.
First, I could define the currency "gold" as follows:
```
./verus -chain=VRSCTEST definecurrency '{"name":"gold","options":32,"currencies":["vrsctest"],"conversions":[0.01],"minpreconversion":[1000],"preallocations":[{"mike@":50000000.00000000}]}'
```
Of course, since this is a test currency, I send myself some to start. The identity of the currency must be funded with at least 10 VRSCTEST before sending the transaction returned from this command to
initiate a currency launch that will start at 50 blocks from when it was made (default), and that must have 1000 VRSCTEST preconverted at 0.01 VRSCTEST per GOLD in order to launch.
All of this happens as part of the mining process, since mining the blocks that launch a currency earn the 0.025% conversion fees of participation
in the launch, converting VRSCTEST to GOLD. I could send the following command before the block where GOLD token launches.
After it launches, the only way at present to create new tokens is with a centralized issuance option. To convert VRSCTEST to GOLD, you could issue the command:
```
./verus -chain=VRSCTEST sendcurrency "*" '[{"address":"mike@","convertto":"gold","preconvert":1,"amount":100}]'
```
That would effectively park my conversion until the token launches, at which point, I will either find 0.975 GOLD in my wallet, or I will have my VRSCTEST back.
Assuming it launches, and I later want to create mycoin, which can be converted to with either GOLD or VRSCTEST, I can create mycoin with:

```
./verus -chain=VRSCTEST definecurrency '{"name":"mycoin","options":33, "proofprotocol":2,"currencies":["vrsctest", "gold"],"minpreconversion":[10000,5.1298],"initialsupply":20000}'
```
In "mycoin", I set proofprotocol to 2, which is PROOF_CHAINID. That means that the controller of the chain ID can mint new coins as follows:

```
./verus -chain=VRSCTEST sendcurrency "mycoin@" '[{"address":"mike@","currency":"mycoin","mintnew":1,"amount":10000}]'
```

### Defining a PBaaS blockchain
```json
  {
  "name": "PBaaSChain",
  "options": 264,
  "currencies": [
    "VRSCTEST"
  ],
  "conversions": [
    1
  ],
  "eras": [
    {
      "reward": 1200000000,
      "decay": 0,
      "halving": 0,
      "eraend": 0
    }
  ],
  "notaries": [
    "Notary1@",
    "Notary2@",
    "Notary3@"
  ],
  "minnotariesconfirm": 2,
  "nodes": [
    {
      "networkaddress": "111.111.111.111:10000",
      "nodeidentity": "Node1@"
    },
    {
      "networkaddress": "111.111.111.112:10000",
      "nodeidentity": "Node2@"
    }
  ],
  "gatewayconvertername": "Bridge",
  "gatewayconverterissuance": 1000000
}
```
The bridge definition has overridable defaults
```json
  {
  "currencies": [
    "VRSCTEST",
    "PBaaSChain",
    "USD"
  ],
  "initialcontributions": [
    380228.12033701,
    0,
    1000000
  ],
  "initialsupply": 3000000
}
```

Now pass those definitions to `definecurrency`
```shell
./verus -chain=vrsctest definecurrency '{"name":"PBaaSChain","options":264,"currencies":["VRSCTEST"],"conversions":[1],"eras":[{"reward":1200000000,"decay":0,"halving":0,"eraend":0}],"notaries":["Notary1@","Notary2@","Notary3@"],"minnotariesconfirm":2,"nodes":[{"networkaddress":"111.111.111.111:10000","nodeidentity":"Node1@"},{"networkaddress":"111.111.111.112:10000","nodeidentity":"Node2@"}],"gatewayconvertername":"Bridge","gatewayconverterissuance":1000000}' '{"currencies":["VRSCTEST","PBaaSChain","USD"],"initialcontributions":[371747.20398827,0,1000000],"initialsupply":3000000}'
```
## Exporting an ID to a PBaaS chain
```
verus -chain=VRSCTEST sendcurrency "*" '[{"address":"IDNAME@","exportto":"PBaaSChainName","exportid":"true","amount":100,"currency":"vrsctest"}]'
```

## Signing transactions from multi-signature IDs (testnet and mainnet)
Create transaction, get raw transaction data:
```
verus sendcurrency <multi-signature-ID>@ '[{"address":"<destination_address>","amount":<transaction_amount>}]'
verus z_getoperationstatus <operation_id_returned_by_sendcurrency>
```
Take the raw hex transaction data provided by z_getoperationstatus to each additional wallet(s) containing the additional signing addresses/IDs:
```
verus signrawtransaction <raw_hex_transaction>
```
After the last necessary signature is applied, broadcast on the network using:
```
verus sendrawtransaction <raw_hex_signed_transaction>
```

## Tokenizing ID control (next generation NFT):
The currency definition has flags OPTION_NFT_TOKEN + OPTION_TOKEN, and a max supply of 1 satoshi that is either pre allocated or pre-converted to. If the token is pre-allocated, then the maximum pre-conversion must be 0.
```
verus -chain=vrsctest definecurrency '{"name":"ID","options":2080,"preallocations":[{"ControlTokenRecipient@":0.00000001}],"maxpreconversion":[0]}'
```

## Creating an identity with a fractional currency as its parent
`registernamecommitment` now takes two more positional arguments to specify a currency parent and a funding address. Use quotes `""` to leave fields blank, the example below specifies a parent currency, vrsc-btc, but no referrer. We're now able to use z_addresses to fund the name commitment and identity registration

```
# verus -chain=vrsctest registernamecommitment name controladdress referral parent sourceoffunds
verus -chain=vrsctest registernamecommitment subID RDnf7mH7RQki9b7PqdBD2Er6WXv3DTawGr "" vrsc-btc zs1s2mteau9tcalvk55cnepw3aq7dr6w7f447pqqkxczat3a02208d3ersx60wz9srw3nkd25ppfny
```
Specify the parent in the identity definition. Enter `false` for `returntx` to sign and submit the id registration, `0` for the `feeoffer` to use the default fee, and the funding identity, transparent address, or z-address
```
# verus -chain=vrsctest registeridentity '{ID registration with name commitment}' returntx feeoffer sourceoffunds

verus -chain=vrsctest registeridentity '{"txid": "67635331cbccb7a2cbf408a9e97b3f8986133964e0315a8b9fd237a5fd95ac8f","namereservation": { "version": 1,  "name": "ID",  "parent": "i84mndBk2Znydpgm9T9pTjVvBnHkhErzLt", "salt": "b7070f2ca7495e49c85ab41b5a368150e2c217be6d08cc4102a1b682cddb6f01", "referral": ""},"identity":{"primaryaddresses":["RDnf7mH7RQki9b7PqdBD2Er6WXv3DTawGr"],"minimumsignatures":1,"name":"ID","parent":"vrsc-btc@"}}' false 0 zs1s2mteau9tcalvk55cnepw3aq7dr6w7f447pqqkxczat3a02208d3ersx60wz9srw3nkd25ppfny
```
If a currency's ID issuance requires permission from the currency's identity then it must sign the name commitment and identity registration. Either use the parent identity to fund those transactions, or receive a raw transaction to give the identity owner to sign by setting `returntx` to `true`

## Limitations in multi-currency to be aware of:
1. (GUI and CLI) You will not be able to make a currency from an ID that has a properly encoded i-address as its actual name, not its calculated ID. Generally, the advice is “don’t do that”. Using an i-address when referring to a currency will only be interpreted as referring to the currency or identity which has that i-address calculated based on its name registration. As a general rule, making an ID with an i-address as its name is not prevented by the protocol, but will cause problems whenever an i-address or name may be used (many cases) and will not be supported for creating currencies. To reduce any potential for user confusion, even though the naming system provides will also be expanding the set of characters that will not be allowed for currency registrations.

2. (GUI) If a currency is supported in the Verus Desktop already, such as BTC or ETH, you will not be able to use those same named currencies as a PBaaS chain. This limitation is considered errata for this testnet release and will not be a limitation before mainnet availability.

## Disclaimer

This is experimental and unfinished software. Use at your own risk! No warranty for any kind of damage!
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The enclosed copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT, OR OTHERWISE, ARISING FROM, OUT OF, OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## VirusTotal Scans
- **MacOS:** https://www.virustotal.com/gui/file/34df5690869a7e86b3e746ae307d67eb8521f54f83e74d9585bb8f5d6f45a464/detection
- **Linux-x86-64:** https://www.virustotal.com/gui/file/d701089cb0751ef502075fb88deb396769e44be42d39838fba17bc1f715dfff3/detection
- **Linux-ARM64:** https://www.virustotal.com/gui/file/28061fd4bc1f8222b422328988f44e1f69d8a929dd2e131f66767c3f8c7b6521/detection
- **Windows:** https://www.virustotal.com/gui/file/f8894346cc258a793ca4a65ef51a1bfea620899bb1a60b44c4b59037b32cdf94/detection

Avast and Kaspersky may flag the software as "not-a-virus" or "PUP". These are warnings that you are installing mining software, which may be installed by a third party to exploit your PC.
To find out more about the false positives, review the following resources:
https://blog.malwarebytes.com/detections/pup-optional-bitcoinminer/
https://www.kaspersky.com/blog/not-a-virus/18015/

## Verifying Downloads
A txt file containing the signer, standard sha256 file checksum, and signature, is included for each download. These packages have been signed with the identity "Verus Coin Foundation Releases@".
1) Extract downloaded archive
2) Verify signature for the extracted archive using the extracted text file.
3) Extract archive to desired directory
### CLI examples
**Verifying file directly**
```
verus verifyfile "Verus Coin Foundation Releases@" "AUdUQgABQSCWioDu90KQzEHNNXmEHZVjnyXsc8uljbDLKwEbFEtHxnsmUqTVoOfbzgSC9BBmVSPfi9EvcFArU6DJPYenntko" "/Downloads/Verus-CLI-Linux-v1.3.0/Verus-CLI-Linux-v1.3.0-x86_64.tar.gz"
```
**Verifying using a checksum**
```
verus verifyhash "Verus Coin Foundation Releases@" "AUdUQgABQSCWioDu90KQzEHNNXmEHZVjnyXsc8uljbDLKwEbFEtHxnsmUqTVoOfbzgSC9BBmVSPfi9EvcFArU6DJPYenntko" "78823589a944d2eddf9cfb9f659b7be9aca1f8b16e1181090d92ce8ad0167e5e"
```

**The result will be true if the signature is valid.**
```
true
```
