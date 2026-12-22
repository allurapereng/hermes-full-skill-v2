# Askardex Gift Claim API

## Endpoint
```
POST https://askardex.com/api/progress-hub/tasks/claim-gift/claim
```

## Headers
```
Content-Type: application/json
User-Agent: Mozilla/5.0
Origin: https://askardex.com
Referer: https://askardex.com/gift
```

## Payload
```json
{
  "partyId": "6f5c4a49712a-askardex::122028d8e1e28b097686b02e3d6b8d3b48d942822a24ca2d50971e1d2f5191f0f745",
  "poolId": "lucky-fb7dfdab-ac83-4362-9110-b96fb7004d36",
  "signature": "6ed48860d3bf0404f88b85e5e2424d06cb2ff09a8c04f54994cc0d308265a002",
  "token": "e30eb6a72f0b3b1829a0026dc5f6b8f75f86fb3551ba9ef7063a3581dd0f1d93"
}
```

## QR Code URL Formats
Both formats work with regex `r'g=([^&]+)&s=([^&]+)&t=([^&]+)'`:

1. **Fragment** (from QR): `https://askardex.com/lucky-gift#g=...&s=...&t=...`
2. **Query**: `https://askardex.com/lucky-gift?g=...&s=...&t=...`

## Response
Success (200):
```json
{
  "awarded": 100,
  "amount": 100,
  "cc": 100
}
```
Extract amount from `awarded` > `amount` > `cc` fallback.

## Implementation Notes
- Timeout: 10 seconds
- Log full payload + response for debugging
- Handle timeout separately from other errors
- Pool ID may have prefix `lucky-` - send full value to API