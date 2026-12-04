# KeePassXC credentials

When an agent needs a password or login for a site or service, get it from
the user's unlocked KeePassXC desktop app. Never ask the user to paste it.

1. `kpxc-browser status` (KeePassXC-Browser protocol;
   one-time `associate` already approved by the user).
2. `kpxc-browser logins URL` lists title / username / uuid only.
3. `kpxc-browser fill URL --cdp-port auto --tab-match {sso_host}
   --user-sel CSS --pass-sel CSS [--index N] [--submit-sel CSS]` fills a
   Chrome tab over CDP. The password stays in-process (native value setter +
   input/change events). Submit only when the task calls for it.
4. MFA/TOTP page (e.g. SSO `/2fa/one-time-password`): `kpxc-browser fill-otp
   URL --cdp-port auto --tab-match {sso_host} [--otp-sel CSS] [--submit-sel CSS]`
   types the entry's current code (`get-totp`) in-process; split digit boxes
   work. `logins` shows a `totp` yes/? column, never the code.
5. Fallback only if the browser-protocol path fails (socket missing, protocol
   error): `kpxc-clip TERM` (kdialog master password,
   clipboard with auto-clear). Synthetic CDP Ctrl+V does **not** paste the
   system clipboard; use a real keyboard paste or ask the user.

Do not:

- Print, log, or echo passwords, TOTP, association keys, or cookies.
- Put a secret in argv, a command line, chat, or a file outside mode 600.
- Extract or reuse a browser extension's KeePassXC association keys or read
  its extension storage. This helper has its own association.

Exit codes: 4 no logins, 5 socket missing, 6 database locked (unlock
KeePassXC), 7 not associated, 8 denied, 9 tab not found.
