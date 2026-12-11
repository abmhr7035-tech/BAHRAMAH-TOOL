#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "================================"
echo "   BAH RAMAH TOOL - MHT"
echo "   جاري تثبيت أدوات بحرأمة"
echo "================================"

if ! command -v pkg >/dev/null 2>&1; then
    echo "هذا المثبت مخصص لتطبيق Termux."
    exit 1
fi

pkg install -y python curl

DEST="$HOME/.local/share/bahramah-tool"
mkdir -p "$DEST"

curl -fsSL \
"https://raw.githubusercontent.com/abmhr7035-tech/BAHRAMAH-TOOL/main/main.py" \
-o "$DEST/main.py"

mkdir -p "$PREFIX/bin"

cat > "$PREFIX/bin/mht" <<'LAUNCHER'
#!/data/data/com.termux/files/usr/bin/bash
exec python "$HOME/.local/share/bahramah-tool/main.py" "$@"
LAUNCHER

chmod +x "$PREFIX/bin/mht"

echo ""
echo "تم تثبيت BAH RAMAH TOOL بنجاح!"
echo "لتشغيل البرنامج اكتب: mht"
