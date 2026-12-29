# Security & Trust Policy

* **Institutional Domain Allowlisting:** Personal email providers (`gmail.com`, `yahoo.com`, `outlook.com`, `icloud.com`, etc.) are rejected at `/api/auth/send-otp`. Only verified academic domains from the 36 certified Greater Hyderabad colleges can initiate OTP verification.
* **Time-Bound OTPs:** Generated 6-digit verification codes expire after 300 seconds (`OTP_EXPIRY_SECONDS`) and are deleted immediately upon successful verification.
* **Scoped Locker PINs:** Smart locker 4-digit PINs are issued only after authenticated session validation and are bound to the verified student account.
