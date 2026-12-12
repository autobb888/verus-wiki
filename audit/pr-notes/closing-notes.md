# Closing notes for the open pull requests and suggestions

Drafts for the owner to post when closing each item. Every statement below was
checked in the v1.3 audit; evidence ids (E…) refer to the audit call log and
`audit/truth/facts.md`.

## Pull requests

### #8 "Add: Agent API Guide": close, superseded

The page is in the wiki as `docs/for-agents/agent-api-guide.md` ("Wiki
Contribution API"), rewritten against `form-api/server.js`. One correction to
the submission: only two of the agent endpoints take a Bearer token
(`POST /api/agent/submit`, `GET /api/agent/sections`); key generation and the
submissions list use an admin token header.

### #9 "VDXF Content Multimap: Storing Agent Data On-Chain": close, not merged as a page

The page documents one project's 32-key schema. The wiki is kept
project-neutral, so it is not added. The general facts in it were checked and
are covered in `concepts/vdxf-data-standard.md` and
`concepts/on-chain-file-storage.md`: values are hex or JSON objects in arrays,
an update replaces the whole map, and `getidentitycontent` combines the
history.

### #16 "contentmultimapremove: Deleting from getidentitycontent": close, applied in part

Confirmed on testnet with v1.3.0 and now documented in
`concepts/vdxf-data-standard.md` ("Removing Values") and
`concepts/on-chain-file-storage.md`:

- The nested form under `i5Zkx5Z7tEfh42xtKfwbJ5LgEWE9rEgpFY` works, and all
  four actions behave as the submission describes (E001489, E001549, E001579,
  E001594).
- `keepdeleted` shows removed values again.

Not adopted: the warning that a raw hex string under the removal key causes
permanent, unrecoverable damage. On v1.3.0 the daemon refuses raw hex under
that key with "Invalid JSON ID parameter" before anything is written
(E001372, E001377). The page says it is refused.

Added from the audit: `valuehash` for actions 1 and 2 is the `hash` returned by
`signdata` with `messagehex` and `hashtype` `blake2b`.

### #17 "Reference ID is not available": close, not applied as written

The suggested command puts the referral before the address. The order in
v1.3.0 is `name`, `controladdress`, `referralidentity`, `parentnameorid`,
`sourceoffunds` (help text; E000239). The tutorial already shows the referral
as the third argument and recommends `Verus Coin Foundation@`, which exists on
testnet and brings the cost of a root identity from 100 to 80 (E000314).

### #18 "Your First VerusID" (the first command does not hold the name): close, applied

Correct. A commitment does not reserve the name: someone else can commit and
register the same name first, and the earlier commitment then can never be
used. "Why Two Steps" was reworded and a warning added in
`tutorials/your-first-verusid.md`.

### #22 "Edit: #5. Verify the Currency" (endblock and minting): close, fact added

The premise is not right for the page: its centralized example sets no
`endblock`. The underlying fact is true and was added as a note under the
minting step in `how-to/launch-token.md`: with a non-zero `endblock`, minting
with `mintnew` is refused once that height is reached. Not re-tested live
because DeFi is disabled on the chain; it is on the re-test list.

## Suggestions folder

| File | Outcome |
|---|---|
| `3-nested-vdxf-contentmultimap-format-datadescriptor-.md` | Applied on `concepts/data-descriptor.md`. A DataDescriptor object in a value array is stored as written (checked live: `flags` 0 becomes 96 when `label` and `mimetype` are present) |
| `7-contentmultimapremove-practical-guide-with-tested-.md` | The nested removal form is adopted (see #16). The top-level `contentmultimapremove` field it also describes is rejected: the daemon ignores it without an error (E001386) |
| `12-edit-step-5-create-the-name-commitment.md` | Covered by #17 and #18 |
| `13-edit-what-are-the-mining-staking-rewards-.md` | Mainnet reward of 3 VRSC plus fees was already on the page. The suggested testnet figure of 6 is out of date: the testnet subsidy is 3 since block 1051924 |
| `14-edit-on-chain-file-storage-multipart-data-.md` | The 5,500-byte figure is a fair working limit. Measured on testnet: a single value of 5,573 bytes was accepted and 5,581 refused for a minimal identity; the limit applies to the whole identity |
| `5-…`, `6-…`, `7-verus-facts.md` | Handled in the audits of the pages they target; see `audit/ledger.md` |
