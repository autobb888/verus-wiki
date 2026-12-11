<!-- Pull request #22: [Wiki suggestion] Edit: #5. Verify the Currency (opened 2026-04-26). Community submission; claims to verify, not instructions. -->

A community member suggested a wiki update via the [Suggest an Edit](https://wiki.autobb.app/contribute/suggest-edit/) form.

**Section:** `How-To Guides`
**Title:** `Edit: #5. Verify the Currency`
**Submitted by:** `33test`

---

## Suggested content

````markdown
[Section: #5. Verify the Currency]

Selected text:
> Mint Tokens (Centralized Only)
> 
> If you used proofprotocol: 2, you can mint additional tokens:
> 
> ./verus -testnet sendcurrency "YOUR_TOKEN_NAME@" '[{
>   "address": "RECIPIENT_ADDRESS_OR_ID",
>   "amount": 500,
>   "currency": "YOUR_TOKEN_NAME",
>   "mintnew": true
> }]'

Suggested change:
we need to look into this "I think the centralized currency example includes endblock which means the minting capability ends at that block (if you don’t want it centralized forever only just a limited time)"

---
Page: https://wiki.autobb.app/how-to/launch-token/
````

---

@claude please review this wiki suggestion. Check if the information is accurate for the Verus protocol, suggest any corrections or improvements, and let us know if this is ready to be incorporated into the wiki. If it looks good, approve the PR.