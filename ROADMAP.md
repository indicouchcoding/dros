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
- [x] indicouchcoding/dros is public
- [x] Signed packages: CI signs with the `DROS_SIGNING_KEY` secret; `dros-keyring` (key 343F 1789 … FC4A EFB1) + `SigLevel = Required` on new installs
- [ ] CI that builds the ISO on every tagged release (GitHub Actions, Arch container)
- [x] Website at https://dros.indicouch.store (site/, GitHub Pages, Cloudflare DNS): landing page, download page, install guide
- [x] Signed ISOs and release.json for the download page (ci/release.sh)
- [x] ISO downloads on Cloudflare R2 (bucket dros-downloads, https://downloads.indicouch.store); CI needs secrets R2_ACCESS_KEY_ID / R2_SECRET_ACCESS_KEY
- [x] First release, v0.1.0 (2026-12-18): ISO on downloads.indicouch.store, checksum and signature verified in CI
- [ ] Real desktop screenshots for the website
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
| Website | Static site on GitHub Pages at dros.indicouch.store; ISOs on Cloudflare R2 at downloads.indicouch.store | Free tier, no download fees, no 2 GB cap; SourceForge's phone check failed |
| Claude on DrOS | Welcome app shortcuts: claude.ai and Claude Code's official installer | Anthropic's desktop app supports Ubuntu/Debian only; on Arch its docs point to the CLI |
| DRO-BS on Linux | Mbed TLS 3 (`mbedtls3`), no browser source, VLC, AJA or WebRTC for now | Arch ships Mbed TLS 4; CEF and the rest add weight |

## Sunday 2026-12-20 — gaming and ease of use (done, testing)
- [x] Steam, Discord, Lutris, MangoHud, GameMode, gamescope, ProtonUp-Qt (AUR, built in CI); multilib on
- [x] DrOS Game Mode session (gamescope + Steam Big Picture; Switch to Desktop)
- [x] DrOS Update app + update notifications; NVIDIA driver (Turing+) installed by the installer when online, or from DrOS Update
- [x] Printing (CUPS + network printers), Flathub in Discover, codecs, thumbnails, NTFS, calculator, partition manager
- [x] Hosting: Node.js, npm, PM2 (apps start at boot via pm2-dros@USER, enabled by the installer), cloudflared + `dros-hosting tunnel <token>`, Hosting Status app
- [ ] Test on real hardware with an NVIDIA card; older NVIDIA (GTX 10xx and earlier) stays on nouveau for now
- [ ] Customization & personality (Win7-style glass, sounds, DrOS Personalize)

## Earlier note for Sunday
Main inspirations: **SteamOS** and **Windows 7**.
1. **Ease of use on the level of Windows**, so new, less tech-savvy users have a solid chance.
2. **More default apps out of the box**: Steam, Discord and other gaming/streaming programs.
3. **Customization, personality and other quality-of-life features.**
