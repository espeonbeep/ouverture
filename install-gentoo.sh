#!/bin/bash
# Install Ouverture on Gentoo from ready-made packages. Run as root:
#   wget -qO- https://raw.githubusercontent.com/espeonbeep/ouverture/dist/install-gentoo.sh | bash
# Adds Ouverture's package server for emerge --getbinpkg. Qt, PyQt6 and Stockfish come from Gentoo's own server.
set -euo pipefail
url=https://raw.githubusercontent.com/espeonbeep/ouverture/dist/binpkgs
die() { echo "Ouverture: $*" >&2; exit 1; }
[[ $EUID -eq 0 ]] || die "please run this as root (first: su)"
command -v emerge >/dev/null || die "emerge not found, this is not Gentoo"
conf=/etc/portage/binrepos.conf
if [[ -f $conf ]]; then
	add() { grep -q "^\[$1\]" "$conf" || cat >> "$conf"; }
else
	mkdir -p "$conf"
	add() { [[ $1 != ouverture ]] && grep -qs "^\[$1\]" "$conf"/* || cat > "$conf/$1.conf"; }
fi

# This server is reached over https; the packages are not signed with a key of their own.
add ouverture <<EOF
[ouverture]
priority = 10
sync-uri = $url
location = /var/cache/binhost/ouverture
verify-signature = false
EOF

# Before the new name the package had another name. It makes room for the new one, the progress of every user stays.
if [[ -d $conf ]]; then rm -f "$conf/tabiya.conf"; fi
if portageq has_version / games-board/tabiya; then
	echo "Replacing the package with the old name."
	emerge --quiet --deselect=y games-board/tabiya
fi

# Gentoo's own package server is preset on new systems, older ones may lack it.
if ! grep -qrs 'binpackages' "$conf" && [[ $(portageq envvar ARCH) == amd64 ]]; then
	add gentoo <<-EOF
	[gentoo]
	priority = 1
	sync-uri = https://distfiles.gentoo.org/releases/amd64/binpackages/23.0/x86-64
	location = /var/cache/binhost/gentoo
	verify-signature = true
	EOF
fi

# Earlier versions of this script made a local overlay with an ebuild that had to be compiled.
old=/var/db/repos/tabiya
if [[ $(cat "$old/profiles/repo_name" 2>/dev/null) == tabiya && $(ls "$old"/games-board) == tabiya ]]; then
	rm -r "$old"
	rm -f /etc/portage/repos.conf/tabiya.conf
	echo "Removed the old local overlay."
fi

[[ -d /etc/portage/gnupg ]] || getuto

# PyQt6 is only fetched ready-made if its USE flags are the ones Gentoo builds it with.
# If a fitting PyQt6 is already there, nothing about it is changed.
if ! portageq has_version / 'dev-python/pyqt6[gui,svg,widgets]'; then
	use='dev-python/pyqt6 X bluetooth dbus gui network opengl printsupport qml quick sql ssl svg vulkan wayland webchannel widgets xml -multimedia'
	portageq has_version / dev-qt/qtwebchannel || use+=$'\ndev-qt/qtwebchannel qml'
	portageq has_version / net-wireless/bluez || use+=$'\nnet-wireless/bluez cups mesh obex readline udev'
	if ! portageq has_version / dev-qt/qtbase; then
		use+=$'\ndev-qt/qtbase X concurrent cups dbus gtk gui icu libinput libproxy network nls opengl sql sqlite ssl udev vulkan wayland widgets xml'
		use+=$'\ndev-qt/qtdeclarative jit network opengl sql ssl svg vulkan wayland widgets'
	fi
	if [[ -f /etc/portage/package.use ]]; then
		grep -qs '^dev-python/pyqt6 X bluetooth' /etc/portage/package.use || echo "$use" >> /etc/portage/package.use
	else
		mkdir -p /etc/portage/package.use
		echo "$use" > /etc/portage/package.use/ouverture
	fi
fi

args=(--getbinpkg --binpkg-respect-use=y --update "$@" "=games-board/ouverture-1.12")
if emerge --usepkgonly --pretend "${args[@]}" >/dev/null 2>&1; then
	args=(--usepkgonly "${args[@]}")
	echo "Everything is available ready-made, nothing has to be compiled."
else
	echo "Not every package fits your system ready-made. Lines with [ebuild] are compiled."
fi
if [[ -t 1 ]] && { : < /dev/tty; } 2>/dev/null; then
	exec emerge --ask "${args[@]}" < /dev/tty
fi
exec emerge "${args[@]}"
