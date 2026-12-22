## 11. graphql-cop — Automated Attack Checklist

```bash
# Install — NOT `pip install graphql-cop`: that name is UNCLAIMED on PyPI,
# so a `pip install` hands execution to whoever registers it. Install from source.
git clone https://github.com/dolevf/graphql-cop && cd graphql-cop && pip install -r requirements.txt

# Run all checks
graphql-cop -t https://target.com/graphql

# With auth
graphql-cop -t https://target.com/graphql \
  -H "Authorization: Bearer TOKEN"

# Checks performed:
# - Introspection enabled
# - Field suggestions enabled
# - GET method supported
# - Query batching enabled
# - Alias overloading
# - Directive overloading
# - Deep recursion allowed
# - Character limit missing
# - Mutation introspection
```

---

