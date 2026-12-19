# MeloFree Android APK + Auto-Sync Kit (Termux + GitHub Actions)

100% gratis, tanpa PC, tanpa Android Studio, dan **setiap update APK bisa langsung di-install menimpa versi lama tanpa uninstall dulu** (`applicationId: com.melofree.app`, keystore tetap di GitHub Secrets, dan `versionCode` otomatis naik pakai `github.run_number`).

## Cara Build dari HP (Termux)
```bash
unzip ~/storage/downloads/melofree-android-kit.zip -d ~/melofree
cd ~/melofree
bash setup-termux.sh
```
Pantau proses build APK:
```bash
gh run list
```
Download APK hasil build (akan muncul juga di tab **Releases** repo GitHub kamu):
```bash
gh release download --pattern "*.apk" -D ~/storage/downloads/
```

## Cara Update Berikutnya (Langsung Timpa Tanpa Uninstall!)
Cukup ganti file `index.html` atau kode aplikasi, lalu jalankan:
```bash
cd ~/melofree
git add . && git commit -m "chore: update melofree" && git push
```
GitHub Actions otomatis menaikkan `versionCode` dan menandatangani APK memakai keystore yang sama.
