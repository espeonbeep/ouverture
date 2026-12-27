# Distributed under the terms of the GNU General Public License v2

EAPI=8

inherit desktop xdg

DESCRIPTION="Chess trainer for openings, middlegame and endgame, with a coach"
HOMEPAGE="@HOME@"
SRC_URI="@CHANNEL@${P}.tar.xz"
S="${WORKDIR}"

LICENSE="GPL-3+ AGPL-3+ Apache-2.0 MIT CC-BY-4.0 CC-BY-SA-4.0 CC0-1.0"
SLOT="0"
KEYWORDS="amd64 arm64 x86"

# The launcher looks for a python that has PyQt6, so the package fits every PYTHON_TARGETS setting.
RDEPEND="
	dev-lang/python:*
	dev-python/pyqt6[gui,svg,widgets]
	games-board/stockfish
	!games-board/tabiya
"

src_install() {
	insinto /usr/share/ouverture
	doins -r ouverture
	dobin share/ouverture
	domenu share/ouverture.desktop
	doicon -s scalable share/ouverture.svg
	dodoc README.md
}
