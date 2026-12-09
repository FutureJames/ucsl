# uConsole setup guide

![Screenshot of the dwm desktop](screenshot.png)

For a uConsole with a Raspberry Pi CM5, running Raspberry Pi OS Trixie with dwm.

## 1. Install the base system

Follow the Install section of
[uconsole-cm5](https://github.com/FutureJames/uconsole-cm5#install). It covers
flashing, Wi-Fi, SSH, updates and the uConsole drivers.

Continue when the built-in screen works and you can connect from your laptop:

```bash
ssh <user>@uconsole.local
```

If `uconsole.local` is not found, run `hostname -I` on the uConsole and use the
IP address instead.

If SSH warns that the host identification has changed because you reflashed the
card, remove only that entry on your laptop:

```bash
ssh-keygen -R uconsole.local
```

## 2. Install the basic packages

```bash
sudo apt update
sudo apt -y install git neovim tmux evtest sysstat colortest curl wget unzip pipx
pipx ensurepath
```

Log out and back in so that the pipx path takes effect.

## 3. Install dwm and st

Install what they need to build and run:

```bash
sudo apt -y install build-essential libx11-dev libxft-dev libxinerama-dev \
  libimlib2-dev libxrender-dev libfontconfig-dev x11-xserver-utils \
  picom feh rofi dash scrot alsa-utils pulseaudio-utils
```

Install the BigBlueTerm Nerd Font:

```bash
mkdir -p ~/.local/share/fonts
cd ~/.local/share/fonts
wget https://github.com/ryanoasis/nerd-fonts/releases/latest/download/BigBlueTerminal.zip
unzip -o BigBlueTerminal.zip
rm BigBlueTerminal.zip
sudo cp BigBlueTerm437NerdFont-Regular.ttf /usr/share/fonts/truetype/
fc-cache -fv
cd
```

Clone the suckless repo and install its scripts:

```bash
git clone https://github.com/FutureJames/ucsl.git ~/.ucsl
cd ~/.ucsl/scripts
chmod +x *.sh
sudo ./install-scripts.sh
```

Compile dwm and st:

```bash
cd ~/.ucsl/dwm && sudo make clean install
cd ~/.ucsl/st && sudo make clean install
cd
```

## 4. Make dwm the default session

dwm needs X11, and Raspberry Pi OS now starts Wayland by default. Add dwm as a
session, and rotate the built-in screen for the login screen and dwm:

```bash
sudo mkdir -p /etc/X11/xorg.conf.d
sudo cp ~/.ucsl/config/system/dwm.desktop /usr/share/xsessions/
sudo cp ~/.ucsl/config/system/90-uconsole-rotate.conf /etc/X11/xorg.conf.d/
```

If the screen is still sideways after the reboot below, run
`ls /sys/class/drm | grep DSI`. Put the name it shows, such as `DSI-1`, in
`/etc/X11/xorg.conf.d/90-uconsole-rotate.conf`.

Switch to X11, then select dwm:

```bash
sudo cp /etc/lightdm/lightdm.conf /etc/lightdm/lightdm.conf.bak
sudo raspi-config nonint do_wayland W1
sudo sed -i -E 's/^(user-session|autologin-session)=.*/\1=dwm/' /etc/lightdm/lightdm.conf
if sudo test -f "/var/lib/AccountsService/users/$USER"; then
  sudo sed -i 's/^XSession=.*/XSession=dwm/' "/var/lib/AccountsService/users/$USER"
fi
sudo reboot
```

To go back to the Raspberry Pi desktop, run this over SSH. If you use the text
login screen below, press F3 there instead:

```bash
sudo raspi-config nonint do_wayland W2
sudo reboot
```

### Optional: text login screen

This replaces the LightDM login screen with a gruvbox text one (greetd and
tuigreet). Save your work and run these commands over SSH.

```bash
sudo apt -y install greetd tuigreet xinit
sudo install -m 755 ~/.ucsl/config/system/ucsl-greeter ~/.ucsl/config/system/start-dwm /usr/local/bin/
sudo cp /etc/greetd/config.toml /etc/greetd/config.toml.bak
sudo sed -i 's|^command = .*|command = "/usr/local/bin/ucsl-greeter"|' /etc/greetd/config.toml
sudo install -d -o "$(sed -n 's/^user = "\(.*\)"/\1/p' /etc/greetd/config.toml)" /var/cache/tuigreet
sudo ln -sf /usr/lib/systemd/system/greetd.service /etc/systemd/system/display-manager.service
sudo systemctl daemon-reload
sudo reboot
```

On the login screen, F3 picks another desktop and F12 opens the power menu. If dwm
does not start, check `~/.cache/startx.log`.

To go back to LightDM, run this over SSH:

```bash
sudo ln -sf /usr/lib/systemd/system/lightdm.service /etc/systemd/system/display-manager.service
sudo systemctl daemon-reload
sudo reboot
```

### Optional: log in automatically

This needs the text login screen. The uConsole then starts straight into dwm, and
the login screen still appears when you log out.

**Anyone who turns the uConsole on gets into your account**, including your files
and any websites you are signed in to. Skip this if you carry it around.

Run this only once, because a second copy can stop greetd from starting:

```bash
sudo tee -a /etc/greetd/config.toml <<EOF

[initial_session]
command = "/usr/local/bin/start-dwm"
user = "$USER"
EOF
sudo reboot
```

To turn it off:

```bash
sudo sed -i '/^\[initial_session\]/,$d' /etc/greetd/config.toml
```

### Optional: boot splash screen

This replaces the Raspberry Pi splash screen with your wallpaper. Note the name
the first command shows, so that you can go back to it.

```bash
plymouth-set-default-theme
sudo mkdir -p /usr/share/plymouth/themes/ucsl
sudo cp ~/.ucsl/config/plymouth/ucsl/* /usr/share/plymouth/themes/ucsl/
sudo cp ~/.ucsl/wallpapers/gruv_10.png /usr/share/plymouth/themes/ucsl/splash.png
sudo plymouth-set-default-theme -R ucsl
```

The last command takes a minute. If it shows an error, do not reboot.

To go back, use the name the first command showed, usually `pix`:

```bash
sudo plymouth-set-default-theme -R pix
```

## 5. Set up the shell

```bash
sudo apt -y install zsh eza ruby-full
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

Answer yes when it offers to make zsh your default shell. Then install the theme,
the plugins and colorls:

```bash
ZC="${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}"
git clone --depth=1 https://github.com/romkatv/powerlevel10k.git "$ZC/themes/powerlevel10k"
git clone https://github.com/zsh-users/zsh-syntax-highlighting.git "$ZC/plugins/zsh-syntax-highlighting"
git clone https://github.com/zsh-users/zsh-autosuggestions "$ZC/plugins/zsh-autosuggestions"
sudo gem install colorls
```

Change these lines in `~/.zshrc`. Keep `plugins` above the line that loads
`oh-my-zsh.sh`:

```bash
ZSH_THEME="powerlevel10k/powerlevel10k"
plugins=(git zsh-autosuggestions zsh-syntax-highlighting)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=#666666"
```

Add this line at the end of `~/.zshrc`, so that zsh finds pipx apps:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Close the terminal, open it again and run:

```bash
p10k configure
```

In `~/.p10k.zsh`, comment out `os_icon` under "Line #1".

That's the basics finished.

## 6. Recommended software (optional)

```bash
sudo DEBIAN_FRONTEND=noninteractive apt -y install \
  firefox-esr surf qutebrowser vlc mpv \
  ranger mc ncdu fdupes fzf ripgrep ack bat entr zoxide rsync rclone \
  htop btop nethogs fastfetch tty-clock \
  nmap fping tshark netcat-openbsd speedtest-cli aria2 httpie \
  micro jq bc most xsel libimage-exiftool-perl \
  newsboat ddgr translate-shell tealdeer khal mutt taskwarrior \
  figlet lolcat cowsay thefuck
```

If apt cannot find one of these, remove it from the list and run the command
again. Debian installs `bat` under the name `batcat`.

Download the tldr pages:

```bash
tldr --update
```

Turn on thefuck by adding this line to `~/.zshrc`:

```bash
eval "$(thefuck --alias)"
```

### YouTube in the terminal

Install mpv and yt-dlp. yt-dlp needs nodejs for full YouTube support:

```bash
sudo apt -y install mpv ffmpeg nodejs
pipx install "yt-dlp[default]"
mkdir -p ~/.config/yt-dlp ~/.config/mpv
cp ~/.ucsl/config/yt-dlp/config ~/.config/yt-dlp/
cp ~/.ucsl/config/mpv/mpv.conf ~/.config/mpv/
```

Add these lines at the end of `~/.zshrc`, then reopen the terminal:

```bash
yts() { mpv "ytdl://ytsearch:$*"; }
yta() { mpv --no-video "ytdl://ytsearch:$*"; }
```

- `yts lofi beats` plays the first search result.
- `yta lofi beats` plays only the sound.
- `mpv "<YouTube link>"` plays a particular video.

Press `q` to stop. If YouTube stops working, run `pipx upgrade yt-dlp`.

### Midnight Commander skin

In Midnight Commander (`mc`), press F9, then choose Options > Appearance > Skin:
`yadt256`.

## 7. Gruvbox themes (optional)

Copy the Neovim, ranger and btop configs. This replaces any files with the same
names:

```bash
mkdir -p ~/.config
cp -r ~/.ucsl/config/nvim ~/.ucsl/config/ranger ~/.ucsl/config/btop ~/.config/
```

**Neovim:** install the plugin manager, then the plugins. Open `nvim` afterwards.

```bash
curl -fLo ~/.local/share/nvim/site/autoload/plug.vim --create-dirs \
  https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim
nvim '+PlugInstall --sync' +qall
```

**ranger:** the theme is on the next time you open it.

**btop:** open `btop`, press Esc, choose Options, and use the left and right arrows
on "Color theme" until you reach `gruv`.

## 8. Gmail in mutt (optional)

Gmail needs an app password, not your normal password. Your Google account must
have 2-Step Verification turned on.

Create an app password at
[myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
Google shows it only once, so leave the page open.

Store it encrypted. gpg asks you to choose a passphrase. The last command asks for
the app password, which you type without the spaces:

```bash
sudo apt -y install mutt pass pinentry-curses w3m
echo 'export GPG_TTY=$TTY' >> ~/.zshrc
export GPG_TTY=$(tty)
gpg --quick-generate-key uconsole-mail default default never
pass init uconsole-mail
pass insert gmail-app
```

Copy the config and open it. This replaces any existing `~/.mutt/muttrc`:

```bash
mkdir -p ~/.mutt ~/.cache/mutt
cp ~/.ucsl/config/mutt/muttrc ~/.mutt/
chmod 700 ~/.mutt ~/.cache/mutt
nvim ~/.mutt/muttrc
```

Fill in your address and name at the top, save with `:wq`, then run `mutt`. Edit
only the copy in `~/.mutt`, so that your address does not end up on GitHub.

mutt keeps unencrypted copies of messages in `~/.cache/mutt`. To avoid that,
delete the `header_cache` and `message_cachedir` lines.

If you lose the uConsole, remove the app password on the same Google page.
Changing your Google password also cancels it. To store a new one, run
`pass insert -f gmail-app`.
