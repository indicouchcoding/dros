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
  palette.env            THE brand palette (placeholder until real DRO colors land)
  render.py              regenerates every brand asset from the palette
iso/                     archiso profile (based on Arch's official "releng" profile)
  profiledef.sh          ISO name, label, boot modes
  packages.x86_64        everything installed on the live system
  pacman.conf            Arch repos + the [dros] repo
  airootfs/              files copied straight onto the live system
  syslinux/ efiboot/ grub/   boot menus (DrOS-branded)
packages/
  dros-branding/         os-release, logo, wallpaper, KDE color scheme + look, SDDM background
  dro-bs/ drotv/ drotube/   app placeholders (skipped while a .wip file is present)
  _app-template/         copy this to package a new DRO app
```

## Changing the look

1. Edit `branding/palette.env` (or replace the mark in `branding/render.py` with the real DRO logo).
2. `pip install cairocffi && python3 branding/render.py`
3. Rebuild. Wallpaper, boot splash, logo and the KDE color scheme all update together.

## Adding a DRO app

1. Fill in `packages/<app>/PKGBUILD` (source URL, how to build or unpack it, icon).
2. Delete `packages/<app>/.wip`.
3. Uncomment the app in `iso/packages.x86_64`.
4. `./build.sh`

## How the branding sticks

Arch's `filesystem` package owns `/usr/lib/os-release` and would reset it to "Arch Linux"
on every update. `dros-branding` ships a pacman hook that re-applies the DrOS identity
after any transaction that touches it, so `fastfetch`, KDE's About page, etc. always say DrOS.
