#!/data/data/com.termux/files/usr/bin/bash
set -eu

REPO_NAME="${1:-melofree}"
KS_FILE="$HOME/.melofree-release.jks"
KS_PASS_FILE="$HOME/.melofree-ks-pass"
ALIAS="melofree"

echo "=== Setup MeloFree Android + Auto-Sync (Termux + GitHub) ==="

# Check dependencies
command -v git >/dev/null || pkg install -y git
command -v gh >/dev/null || pkg install -y gh
command -v keytool >/dev/null || pkg install -y openjdk-17

if ! gh auth status >/dev/null 2>&1; then
  echo "Silakan login GitHub dulu:"
  gh auth login
fi

# Generate persistent keystore ONCE (backup ~/.melofree-release.jks jangan dihapus!)
if [ ! -f "$KS_FILE" ]; then
  KS_PASS=$(tr -dc 'A-Za-z0-9' </dev/urandom | head -c 20)
  echo "$KS_PASS" > "$KS_PASS_FILE"
  chmod 600 "$KS_PASS_FILE"
  keytool -genkeypair -v \
    -keystore "$KS_FILE" \
    -alias "$ALIAS" \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$KS_PASS" -keypass "$KS_PASS" \
    -dname "CN=MeloFree, OU=Personal, O=MeloFree, L=Denpasar, S=Bali, C=ID"
  echo "[OK] Keystore dibuat di: $KS_FILE"
else
  KS_PASS=$(cat "$KS_PASS_FILE")
  echo "[OK] Memakai keystore lama di: $KS_FILE (bisa install timpa!)"
fi

if [ ! -d ".git" ]; then
  git init -b main
fi
git add .
git commit -m "feat: initial melofree android + autosync" || true

if ! git remote get-url origin >/dev/null 2>&1; then
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
else
  git push -u origin main
fi

# Set persistent signing secrets via gh CLI
base64 -w 0 "$KS_FILE" | gh secret set KEYSTORE_BASE64
gh secret set KEYSTORE_PASSWORD -b "$KS_PASS"
gh secret set KEY_ALIAS -b "$ALIAS"
gh secret set KEY_PASSWORD -b "$KS_PASS"

echo "[OK] Secrets signing tersimpan di GitHub!"
gh workflow run "Update MeloFree Playlist" || true
gh workflow run "Build MeloFree APK (Signed)" || true
echo "=== SELESAI! Cek progress build dengan: gh run list ==="
