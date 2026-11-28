# Incident Report: Credential Exposure, March 2026

On March 11, 2026, an engineer accidentally committed a read-only analytics API key to a public repository.  The key was detected by automated secret scanning after 41 minutes and revoked 9 minutes later.

Access logs show the key was used twice from an unknown IP address during the exposure window.  Both requests listed dashboard names and did not read customer data.  No customer data was exposed.

Root cause: the pre-commit secret scanner was disabled on the engineer's laptop after an operating system upgrade.  Corrective actions: the scanner is now enforced in CI as a required check, keys are scoped per service, and all long-lived keys were rotated by March 20.  Incident severity was rated 3 on a scale of 1 to 4.
