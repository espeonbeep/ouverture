#!/bin/bash
# Build everything a new version needs: archive, Gentoo binary package, Arch PKGBUILD, installers and latest.json.
# Usage: release.sh VERSION CHANNEL_URL HOME_URL OUTPUT_DIR [GENTOO_ROOT]
#   WINDOWS=1    in the environment: also build OuvertureSetup.exe (needs makensis)
#   CHANNEL_URL  where OUTPUT_DIR will be reachable, e.g. https://raw.githubusercontent.com/OWNER/ouverture/dist/
#   GENTOO_ROOT  an unpacked Gentoo stage3 with the package tree, used to build the binary package (run as root)
set -euo pipefail
ver=$1 url=${2%/}/ home=$3 out=$(mkdir -p "$4" && cd "$4" && pwd) root=${5:-}
top=$(cd "$(dirname "$0")/.." && pwd)
[[ $ver =~ ^[0-9]+\.[0-9]+$ ]] || { echo "version must look like 1.2"; exit 1; }
cd "$top"
echo "__version__ = '$ver'" > ouverture/version.py
python3 -m unittest discover -s tests 2>&1 | tail -3
[[ ${PIPESTATUS[0]} -eq 0 ]] || exit 1

work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
cp -r ouverture share README.md LICENSE "$work/"
cp -r packaging/bridge "$work/tabiya"		# lets installations before the new name update
find "$work" -name __pycache__ -prune -exec rm -r {} +
echo "$url" > "$work/ouverture/channel.txt"
chmod -R u=rwX,go=rX "$work"
rm -f "$out"/ouverture-*.tar.xz
tar -C "$work" --sort=name --owner=0 --group=0 --numeric-owner -cf - ouverture tabiya share README.md LICENSE | xz -T0 -6 > "$out/ouverture-$ver.tar.xz"
sum=$(sha256sum "$out/ouverture-$ver.tar.xz" | cut -d' ' -f1)
fill() { sed -e "s,@CHANNEL@,$url,g; s,@HOME@,$home,g; s,@VERSION@,$ver,g; s,@SHA256@,$sum,g" "$1"; }
fill packaging/arch/PKGBUILD > "$out/PKGBUILD"
fill packaging/gentoo/install.sh > "$out/install-gentoo.sh"
fill packaging/linux/install.sh > "$out/install-linux.sh"
# The Windows installer brings Python and Qt; the app in it updates itself, so it need not be new for every version.
[[ -z ${WINDOWS:-} ]] || packaging/windows/build.sh "$out/ouverture-$ver.tar.xz" "$out"

if [[ -n $root ]]; then
	ov=$root/var/db/repos/ouverture-build
	rm -rf "$ov" "$root/var/cache/ouverture"; mkdir -p "$ov"/{metadata,profiles,games-board/ouverture} "$root/etc/portage/repos.conf" "$root/var/cache/distfiles"
	echo ouverture > "$ov/profiles/repo_name"
	printf 'masters = gentoo\nthin-manifests = true\n' > "$ov/metadata/layout.conf"
	fill packaging/gentoo/ouverture.ebuild > "$ov/games-board/ouverture/ouverture-$ver.ebuild"
	printf '[ouverture]\nlocation = /var/db/repos/ouverture-build\n' > "$root/etc/portage/repos.conf/ouverture-build.conf"
	cp "$out/ouverture-$ver.tar.xz" "$root/var/cache/distfiles/"
	chroot "$root" /bin/bash -lc "set -e; export PKGDIR=/var/cache/ouverture BINPKG_FORMAT=gpkg FEATURES='-binpkg-signing -binpkg-multi-instance -network-sandbox -pid-sandbox -ipc-sandbox -sandbox -usersandbox'
		e=/var/db/repos/ouverture-build/games-board/ouverture/ouverture-$ver.ebuild; ebuild \$e manifest; ebuild \$e clean package; emaint -f binhost"
	rm -rf "$out/binpkgs"; cp -r "$root/var/cache/ouverture" "$out/binpkgs"
	rm -rf "$ov" "$root/etc/portage/repos.conf/ouverture-build.conf" "$root/var/cache/ouverture"
fi
# last, so that a half finished release is never announced
printf '{"version": "%s", "file": "ouverture-%s.tar.xz", "sha256": "%s"}\n' "$(python3 -c 'import sys; from ouverture import update; print(update.order(sys.argv[1]))' "$ver")" "$ver" "$sum" > "$out/latest.json"
find "$out" -type f -printf '%P  %s\n'
