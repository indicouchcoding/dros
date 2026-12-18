# DrOS roadmap

## v0.1 — Branded live ISO  ← we are here
- [x] archiso profile based on Arch `releng`, rebranded boot menus (BIOS + UEFI)
- [x] KDE Plasma (Wayland) live desktop, SDDM autologin, NetworkManager, PipeWire
- [x] `dros-branding`: os-release + pacman hook, logo, wallpaper, color scheme, Plasma look, SDDM background
- [x] Local `[dros]` package repo built by `build.sh`
- [x] Package skeletons for DRO-BS, DroTV, DroTube
- [x] First real build (GitHub Actions) + UEFI boot test in VirtualBox — desktop, autologin, wallpaper OK
- [ ] BIOS boot test
- [x] Verify in VM: boot screen, space theme
- [x] Logo v1 "Crystal Orbit" + space palette, space wallpaper, branded boot menu
- [x] Boot screen (Plymouth): orbiting moon + XP/7-style loading bar

## v0.2 — DRO apps on board
- [x] DRO-BS 1.3.0 packaged and in the ISO (built once by build-packages.yml, pinned to the taskbar)
- [ ] Verify DRO-BS in VM: launches, screen capture (PipeWire portal), recording
- [ ] DRO-BS Linux branding: app name/window title still say OBS-Studio-Rust (fix in the DRO-BS repo)
- [ ] DroTube (needs a GitHub repo under indicouchcoding; BSD-4 advertising clause)
- [ ] DroTV (decision pending: ship without the third-party "Watch providers" feature)
- [ ] DRO-Sidian: build as an original app (no code yet)
- [ ] Pin the other DRO apps to the taskbar as they land
- [x] "Welcome to DrOS" first-login app: updates, apps, personalize, DRO-BS, Claude (claude.ai + Claude Code via Anthropic's official installer), Install DrOS on the live ISO

## v0.3 — Installer
- [x] Calamares 3.4 installer (AUR, prebuilt in CI) with DrOS branding: logo, space sidebar, 5-slide slideshow
- [x] Offline install: copies the live image, then strips live-only config (auto-login, live user, NOPASSWD sudo, empty root password, archiso services)
- [x] GRUB (UEFI + BIOS), plymouth boot screen carried over, optional LUKS1 encryption
- [x] Full install verified in VirtualBox (UEFI): GRUB, boot screen, login, DRO-BS, installer removed
- [ ] BIOS install test
- [x] Space-themed GRUB menu (dros-grub-theme), entries named "DrOS"

## v1.0 — Real distribution
- [x] `[dros]` repo published to the GitHub Release "repo" by every main build; installed systems use it
- [ ] Make indicouchcoding/dros public (needed for installed systems to reach the repo)
- [ ] Package signing: add a `DROS_SIGNING_KEY` Actions secret (CI already signs when it exists), then a `dros-keyring` package and `SigLevel = Required`
- [ ] CI that builds the ISO on every tagged release (GitHub Actions, Arch container)
- [ ] Website + download page, checksums and signatures for each ISO
- [ ] Trademark check: "Arch Linux" name/logo must not be used for DrOS itself;
      saying "based on Arch Linux" is fine

## Decisions so far
| Topic | Choice | Why |
|---|---|---|
| Base | Arch Linux via archiso | Official tooling, rolling release |
| Desktop | KDE Plasma 6 (Wayland) | Most brandable desktop; color schemes, look-and-feel packages |
| Login | SDDM (Breeze theme, DrOS background) | Plasma default |
| Networking | NetworkManager | Desktop-friendly; replaces releng's systemd-networkd + iwd |
| Logo | Crystal Orbit: faceted crystal, orbiting ring and moon | A symbol of our own; Windows 7-era gloss without Microsoft's marks; animates naturally |
| Theme | Space: Deep Space, Nebula, Cobalt, Ice, Aurora, Comet | Fits the orbit logo and the "new era" story |
| Typeface | Outfit (wordmark), Inter (UI), JetBrains Mono (mono) | |
| Packaging | Own `[dros]` pacman repo | Same model as EndeavourOS/Manjaro; updates flow through pacman |
| Heavy apps | Built once by CI, published as `pkg-*` releases, downloaded by the ISO build | Keeps ISO builds ~30 min |
| Claude on DrOS | Welcome app shortcuts: claude.ai and Claude Code's official installer | Anthropic's desktop app supports Ubuntu/Debian only; on Arch its docs point to the CLI |
| DRO-BS on Linux | Mbed TLS 3 (`mbedtls3`), no browser source, VLC, AJA or WebRTC for now | Arch ships Mbed TLS 4; CEF and the rest add weight |
