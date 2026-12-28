# Install or update:  makepkg -si
pkgname=ouverture
pkgver=1.11
pkgrel=1
epoch=1
pkgdesc='Chess trainer for openings, middlegame and endgame, with a coach'
arch=('any')
url='https://github.com/espeonbeep/ouverture'
license=('GPL-3.0-or-later' 'AGPL-3.0-or-later' 'Apache-2.0' 'MIT' 'CC-BY-4.0' 'CC-BY-SA-4.0' 'CC0-1.0')
replaces=('tabiya')
conflicts=('tabiya')
depends=('python' 'python-pyqt6' 'qt6-svg' 'hicolor-icon-theme')
optdepends=('stockfish: move ratings, the coach and games against the engine (AUR, strongly recommended)'
            'qt6-multimedia: play sounds through Qt'
            'qt6-wayland: Wayland')
source=("https://raw.githubusercontent.com/espeonbeep/ouverture/dist/ouverture-$pkgver.tar.xz")
sha256sums=('7e65a79be0a232f390027976c87dfd32506499b6f3d6aa5ebb3afca03cffc792')

package() {
  install -d "$pkgdir/usr/share/ouverture"
  cp -r "$srcdir/ouverture" "$pkgdir/usr/share/ouverture/"
  install -Dm755 "$srcdir/share/ouverture" -t "$pkgdir/usr/bin/"
  install -Dm644 "$srcdir/share/ouverture.desktop" -t "$pkgdir/usr/share/applications/"
  install -Dm644 "$srcdir/share/ouverture.svg" -t "$pkgdir/usr/share/icons/hicolor/scalable/apps/"
  install -Dm644 "$srcdir/ouverture/pieces/LICENSES.md" "$pkgdir/usr/share/licenses/$pkgname/PIECES.md"
  install -Dm644 "$srcdir/LICENSE" -t "$pkgdir/usr/share/licenses/$pkgname/"
}
