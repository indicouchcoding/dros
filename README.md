# DrOS

An Arch Linux–based operating system with DRO branding and the DRO ecosystem apps
(DRO-BS, DroTV, DroTube) built in.

**Status: v0.1 scaffold.** Builds a bootable, branded *live* ISO with a KDE Plasma
desktop. There's no installer yet (see [ROADMAP.md](ROADMAP.md)).

## Build the ISO

You need roughly 15 GB of free disk space and a network connection.

**On Arch Linux:**

```sh
sudo pacman -S --needed archiso base-devel
./build.sh
```

**Anywhere else (macOS, Windows/WSL2, other Linux), with Docker or Podman:**

```sh
./build.sh --docker
```

The ISO is written to `out/dros-YYYY.MM.DD-x86_64.iso`.

## Try it in a VM

```sh
# Arch: sudo pacman -S qemu-desktop edk2-ovmf
run_archiso -u -i out/dros-*.iso       # UEFI boot (comes with archiso)
```

Or use VirtualBox, GNOME Boxes or UTM with an x86_64 VM: 4 GB RAM, EFI enabled.
The live session logs in automatically as user `dro` (no password, sudo allowed).

## Layout

```
build.sh                 builds packages → local [dros] repo → ISO
branding/
  logo.py                the Crystal Orbit logo, as code (color, one-color, app icon, animation layers)
  palette.env            the space palette (Deep Space, Nebula, Cobalt, Ice, Aurora, Comet)
  render.py              regenerates every brand asset: wallpaper, boot screen, boot menu, KDE colors
  fonts/                 Outfit Bold, used for the "DrOS" wordmark
iso/                     archiso profile (based on Arch's official "releng" profile)
  profiledef.sh          ISO name, label, boot modes
  packages.x86_64        everything installed on the live system
  pacman.conf            Arch repos + the [dros] repo
  airootfs/              files copied straight onto the live system
  syslinux/ efiboot/ grub/   boot menus (DrOS-branded)
packages/
  dros-branding/         os-release, logo, wallpaper, KDE color scheme + look, start button, SDDM background
  dros-plymouth/         boot screen: the logo's moon orbits the crystal above an XP/7-style loading bar
  dro-bs/ drotv/ drotube/   app placeholders (skipped while a .wip file is present)
  _app-template/         copy this to package a new DRO app
```

## Changing the look

1. Edit `branding/palette.env` (colors) or `branding/logo.py` (the logo).
2. Install the wordmark font once: `cp branding/fonts/Outfit-Bold.ttf ~/.fonts/ && fc-cache -f`
3. `pip install cairocffi cairosvg shapely && python3 branding/render.py`
4. Rebuild. Logo files, wallpaper, boot screen, boot menu and KDE colors all update together.

## Adding a DRO app

1. Fill in `packages/<app>/PKGBUILD` (source URL, how to build or unpack it, icon).
2. Delete `packages/<app>/.wip`.
3. Uncomment the app in `iso/packages.x86_64`.
4. `./build.sh`

## How the branding sticks

Arch's `filesystem` package owns `/usr/lib/os-release` and would reset it to "Arch Linux"
on every update. `dros-branding` ships a pacman hook that re-applies the DrOS identity
after any transaction that touches it, so `fastfetch`, KDE's About page, etc. always say DrOS.
