# Golden Touch Foundation Android app

This Android wrapper loads the official HTTPS PWA at https://goldentouchfoundation.co.ke. It is built by GitHub Actions as a debug-signed APK for testing. Before a Play Store release, configure a private release signing key in GitHub Actions secrets and add the resulting SHA-256 fingerprint to `/.well-known/assetlinks.json` for verified Android App Links / Trusted Web Activity support. Never commit a keystore or signing password.
