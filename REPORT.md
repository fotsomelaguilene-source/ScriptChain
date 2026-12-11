# Report · Lab 2 applied to ScriptChain

**Team:** Franck · Kelly

## K1-K4 implementation summary

The Script Service response models, store read methods, read routes, and security tests are implemented.

## Security review

1. A JWT has a header, payload, and signature. The signature is HMAC-SHA256 in HS256 mode for this project; the shared secret is used to create and verify it. The header and payload are encoded but not secret.
2. The signature proves the token has not been altered and was signed by a party holding the secret. `exp` rejects tokens after their expiry time, limiting reuse of stolen or old credentials.
3. HS256 services must share the exact same secret because the same secret signs and verifies each token. A weak, exposed, or environment-mismatched secret allows forgery or authentication failures. RS256 uses an asymmetric private/public key pair: issuers sign with the private key and services verify with the public key, so services do not need the signing secret.
4. A token with `sub: "admin"` is refused because the code validates `sub` as a UUID, while `admin` is not a UUID.
5. `401` means the caller is not authenticated or the token is invalid, expired, wrong-signed, unknown-role, or has an invalid subject. `403` means the caller is authenticated but lacks permission, for example an examiner calling the exams-officer-only create-batch operation.
