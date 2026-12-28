#!/bin/bash
# Install or update Ouverture on any Linux distribution, for your own user:
#   curl -fsSL https://raw.githubusercontent.com/espeonbeep/ouverture/dist/install-linux.sh | bash
# PyQt6 and Stockfish come from the distribution where possible (asks for the administrator password), otherwise from PyPI
# and the Stockfish project. Ouverture itself goes to ~/.local and keeps itself up to date.
# Remove it again with:  curl -fsSL https://raw.githubusercontent.com/espeonbeep/ouverture/dist/install-linux.sh | bash -s remove
set -euo pipefail
url=https://raw.githubusercontent.com/espeonbeep/ouverture/dist/ ver=1.12 sum=ff7755e1b2dad446df91e1cac207bfb1337b2cc113bd97b4a275d71fa7efe12c
say() { echo "Ouverture: $*"; }
die() { echo "Ouverture: $*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }
[[ -n ${HOME:-} && $HOME != / && -d $HOME ]] || die "your home folder was not found"
data=${XDG_DATA_HOME:-$HOME/.local/share} bin=$HOME/.local/bin
own=$data/ouverture base=$data/ouverture/base venv=$data/ouverture/python old=$data/tabiya
# before the new name the folder had another name; until the new launcher is in place a link keeps the old one working
if [[ -d $old && ! -L $old && ! -e $own ]]; then mv "$old" "$own"; ln -s "$own" "$old"; fi

if [[ ${1:-} == remove ]]; then
	rm -rf "${own:?}/base" "${own:?}/python" "${own:?}/app" "${own:?}/engine"
	[[ ! -L $old ]] || rm "$old"
	rm -f "$bin"/{ouverture,tabiya} "$data/applications"/{ouverture,tabiya}.desktop "$data/icons/hicolor/scalable/apps"/{ouverture,tabiya}.svg
	say "removed. Your progress stays in $own/user.sqlite"
	exit
fi
have emerge && die "for Gentoo there is a better way. As root: wget -qO- ${url}install-gentoo.sh | bash"
[[ $EUID -ne 0 || -n ${OUVERTURE_AS_ROOT:-} ]] || die "please run this as your normal user, not as root"

get() { if have curl; then curl -fsSL "$1" -o "$2"; elif have wget; then wget -qO "$2" "$1"; else die "curl or wget is needed"; fi; }
as_root() {
	if [[ $EUID -eq 0 ]]; then "$@"; return; fi
	{ : < /dev/tty; } 2>/dev/null || return 1
	if have sudo; then sudo "$@" < /dev/tty
	elif have doas; then doas "$@" < /dev/tty
	else echo "The password of root is needed to install packages."; su -c "$(printf '%q ' "$@")" < /dev/tty; fi
}
# prints the first python that is new enough and passes a test
python_with() {
	local p
	for p in "$venv/bin/python" python3 python3.15 python3.14 python3.13 python3.12 python3.11; do
		if have "$p" && "$p" -c "import sys; assert sys.version_info >= (3, 11); $1" >/dev/null 2>&1; then command -v "$p"; return; fi
	done
}
qt='from PyQt6 import QtCore, QtGui, QtWidgets, QtSvg'
engine() { have stockfish || [[ -x /usr/games/stockfish || -x $own/engine/stockfish ]]; }

py=$(python_with "$qt")
if [[ -z $py ]] || ! engine; then
	say "fetching PyQt6 and Stockfish from your distribution"
	if have apt-get; then
		as_root env DEBIAN_FRONTEND=noninteractive sh -c 'apt-get update -q; apt-get install -y -q python3-pyqt6 python3-pyqt6.qtsvg python3-pyqt6.qtmultimedia libxcb-cursor0 stockfish' || true
	elif have dnf; then as_root sh -c 'dnf install -y python3-pyqt6 stockfish || dnf install -y python3-pyqt6' || true
	elif have zypper; then as_root sh -c 'zypper -n install python3-PyQt6 stockfish || zypper -n install python3-PyQt6' || true
	elif have pacman; then as_root pacman -S --needed --noconfirm python-pyqt6 qt6-svg qt6-multimedia || true
	elif have xbps-install; then as_root xbps-install -Sy python3-PyQt6 python3-PyQt6-svg python3-PyQt6-multimedia stockfish || true
	elif have apk; then as_root sh -c 'apk add py3-pyqt6 stockfish || apk add py3-pyqt6' || true
	elif have eopkg; then as_root eopkg install -y python-pyqt6 stockfish || true
	else say "unknown package manager"; fi
	py=$(python_with "$qt")
fi
if [[ -z $py ]]; then
	maker=$(python_with 'import venv, ensurepip')
	if [[ -z $maker ]] && have apt-get; then
		as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y -q python3-venv libxcb-cursor0 libegl1 libgl1 libxkbcommon-x11-0 || true
		maker=$(python_with 'import venv, ensurepip')
	fi
	[[ -n $maker ]] || die "Python 3.11 or newer with the module venv is needed. Please install it and start again."
	say "fetching PyQt6 from PyPI into a folder of its own (about 100 MB)"
	"$maker" -m venv "$venv"
	"$venv/bin/python" -m pip install -q --disable-pip-version-check PyQt6
	py=$venv/bin/python
	"$py" -c "$qt" || die "PyQt6 does not start on this system, see the message above"
fi

mkdir -p "$own" "$bin" "$data/applications" "$data/icons/hicolor/scalable/apps"
tmp=$(mktemp -d "$own/.install.XXXXXX")
trap 'rm -rf "${tmp:?}"' EXIT
say "fetching Ouverture $ver"
get "${url}ouverture-$ver.tar.xz" "$tmp/archive"
echo "$sum  $tmp/archive" | sha256sum -c >/dev/null || die "the download is damaged, please try again"
mkdir "$tmp/new"
"$py" -c 'import sys, tarfile; tarfile.open(sys.argv[1]).extractall(sys.argv[2], filter="data")' "$tmp/archive" "$tmp/new"
[[ ! -d $base ]] || mv "$base" "$tmp/old"
rm -rf "$tmp/new/tabiya"
mv "$tmp/new" "$base"
cat > "$bin/ouverture" <<EOF
#!/bin/sh
export PYTHONPATH="$base\${PYTHONPATH:+:\$PYTHONPATH}"
exec "$py" -P -m ouverture "\$@"
EOF
chmod +x "$bin/ouverture"
[[ ! -L $old ]] || rm "$old"
rm -f "$bin/tabiya" "$data/applications/tabiya.desktop" "$data/icons/hicolor/scalable/apps/tabiya.svg"
cp "$base/share/ouverture.svg" "$data/icons/hicolor/scalable/apps/"
sed "s,^Exec=.*,Exec=\"$bin/ouverture\"," "$base/share/ouverture.desktop" > "$data/applications/ouverture.desktop"
if have update-desktop-database; then update-desktop-database -q "$data/applications" || true; fi

if ! engine && [[ $(uname -m) == x86_64 ]]; then
	say "fetching Stockfish from its project page (about 80 MB)"
	PYTHONPATH=$base "$py" -P -c 'from ouverture import engine; engine.download()' || say "that did not work; the app offers it again under Settings, Engine and data"
fi
QT_QPA_PLATFORM=offscreen "$bin/ouverture" --selftest || die "it is installed but does not start, see the message above"
say "ready. Start it from the menu or with: $bin/ouverture"
