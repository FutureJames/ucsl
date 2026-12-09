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
session:

```bash
sudo tee /usr/share/xsessions/dwm.desktop <<'DESKTOP'
[Desktop Entry]
Name=dwm
Comment=Dynamic window manager
Exec=/usr/local/bin/dwm
Type=Application
DESKTOP
```

Rotate the built-in screen for the login screen and dwm:

```bash
sudo mkdir -p /etc/X11/xorg.conf.d
sudo tee /etc/X11/xorg.conf.d/90-uconsole-rotate.conf <<'XORG'
Section "Monitor"
    Identifier "DSI-2"
    Option "Rotate" "right"
EndSection
XORG
```

If the screen is still sideways after the reboot below, run
`ls /sys/class/drm | grep DSI` and use the name it shows, such as `DSI-1`.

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

To go back to the Raspberry Pi desktop, run this over SSH:

```bash
sudo raspi-config nonint do_wayland W2
sudo reboot
```

### Optional: login screen theme

```bash
sudo cp /etc/lightdm/pi-greeter.conf /etc/lightdm/pi-greeter.conf.bak
sudo tee /etc/lightdm/pi-greeter.conf <<'GREETER'
[greeter]
desktop_bg=#00574C
wallpaper_mode=crop
gtk-theme-name=Emacs
gtk-icon-theme-name=hicolor
gtk-font-name=BigBlueTerm437NerdFont 15
hide-user-image = true
GREETER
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
echo '--js-runtimes node' >> ~/.config/yt-dlp/config
echo 'ytdl-format=bestvideo[height<=?720]+bestaudio/best' >> ~/.config/mpv/mpv.conf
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

These commands create the config files, so there is nothing to copy from an old
SD card. They replace any existing `init.vim`, `gruvbox.py` and `gruv.theme`.

### Neovim

```bash
mkdir -p ~/.config/nvim
cat > ~/.config/nvim/init.vim <<'EOF'
call plug#begin()
Plug 'morhetz/gruvbox'
call plug#end()

set number
set mouse=a
set ignorecase smartcase
set expandtab shiftwidth=4 tabstop=4
set termguicolors
set background=dark
silent! colorscheme gruvbox
EOF
curl -fLo ~/.local/share/nvim/site/autoload/plug.vim --create-dirs \
  https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim
```

Open `nvim`, run `:PlugInstall`, then quit with `:qa` and open it again.

### ranger

```bash
mkdir -p ~/.config/ranger/colorschemes
cat > ~/.config/ranger/colorschemes/gruvbox.py <<'EOF'
from ranger.colorschemes.default import Default
from ranger.gui.color import default, normal, bold, reverse

BG = 235
GRAY = 245
FG = 223
RED = 167
GREEN = 142
YELLOW = 214
BLUE = 109
PURPLE = 175
AQUA = 108
ORANGE = 208


class Scheme(Default):
    progress_bar_color = BLUE

    def use(self, context):
        fg, bg, attr = Default.use(self, context)

        if context.reset:
            return fg, bg, attr

        if context.in_browser:
            fg, bg = FG, default
            attr = reverse if context.selected else normal

            if context.directory:
                fg = BLUE
                attr |= bold
            elif context.executable and not context.link:
                fg = GREEN
                attr |= bold
            if context.container:
                fg = RED
            if context.image:
                fg = PURPLE
            elif context.video or context.audio:
                fg = ORANGE
            elif context.document:
                fg = YELLOW
            if context.link:
                fg = AQUA if context.good else RED
            if context.empty or context.error:
                fg = RED
            if context.border:
                fg = GRAY
            if context.tag_marker and not context.selected:
                fg = RED
                attr |= bold
            if not context.selected and (context.cut or context.copied):
                fg = GRAY
            if context.main_column and context.marked:
                fg = YELLOW
                attr |= bold

        elif context.in_titlebar:
            if context.hostname:
                fg = RED if context.bad else GREEN
            elif context.directory:
                fg = BLUE
            elif context.link:
                fg = AQUA
            elif context.tab:
                fg = YELLOW if context.good else GRAY
            else:
                fg = FG

        elif context.in_statusbar:
            if context.permissions:
                fg = RED if context.bad else AQUA
            if context.message and context.bad:
                fg = RED
            if context.loaded:
                fg, bg = BG, BLUE

        return fg, bg, attr
EOF
grep -qxF 'set colorscheme gruvbox' ~/.config/ranger/rc.conf 2>/dev/null || \
  echo 'set colorscheme gruvbox' >> ~/.config/ranger/rc.conf
```

### btop

```bash
mkdir -p ~/.config/btop/themes
cat > ~/.config/btop/themes/gruv.theme <<'EOF'
# Text and background
theme[main_bg]="#282828"
theme[main_fg]="#ebdbb2"
theme[title]="#fbf1c7"
theme[hi_fg]="#fe8019"
theme[selected_bg]="#504945"
theme[selected_fg]="#fabd2f"
theme[inactive_fg]="#665c54"
theme[graph_text]="#a89984"
theme[meter_bg]="#3c3836"
theme[proc_misc]="#8ec07c"

# Box outlines
theme[cpu_box]="#83a598"
theme[mem_box]="#b8bb26"
theme[net_box]="#d3869b"
theme[proc_box]="#fe8019"
theme[div_line]="#504945"

# Temperature and CPU: green, yellow, red
theme[temp_start]="#b8bb26"
theme[temp_mid]="#fabd2f"
theme[temp_end]="#fb4934"
theme[cpu_start]="#b8bb26"
theme[cpu_mid]="#fabd2f"
theme[cpu_end]="#fb4934"

# Memory and disks
theme[free_start]="#79740e"
theme[free_mid]="#98971a"
theme[free_end]="#b8bb26"
theme[cached_start]="#076678"
theme[cached_mid]="#458588"
theme[cached_end]="#83a598"
theme[available_start]="#b57614"
theme[available_mid]="#d79921"
theme[available_end]="#fabd2f"
theme[used_start]="#9d0006"
theme[used_mid]="#cc241d"
theme[used_end]="#fb4934"

# Network
theme[download_start]="#076678"
theme[download_mid]="#458588"
theme[download_end]="#83a598"
theme[upload_start]="#8f3f71"
theme[upload_mid]="#b16286"
theme[upload_end]="#d3869b"

# Process list
theme[process_start]="#b8bb26"
theme[process_mid]="#fabd2f"
theme[process_end]="#fb4934"
EOF
```

Open `btop`, press Esc, choose Options, and use the left and right arrows on
"Color theme" until you reach `gruv`.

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

Create the config. This replaces any existing `~/.mutt/muttrc`:

```bash
mkdir -p ~/.mutt ~/.cache/mutt
cat > ~/.mutt/muttrc <<'EOF'
# Account: change these two lines
set my_email = "you@gmail.com"
set realname = "Your Name"

set from = $my_email
set use_from = yes
set ssl_force_tls = yes

# Receiving
set imap_user = $my_email
set imap_pass = "`pass show gmail-app`"
set folder = "imaps://imap.gmail.com/"
set spoolfile = "+INBOX"
set postponed = "+[Gmail]/Drafts"
set trash = "+[Gmail]/Trash"
set mail_check = 60
mailboxes +INBOX "+[Gmail]/Sent Mail" "+[Gmail]/Drafts" "+[Gmail]/All Mail"

# Sending (Gmail saves its own copy of sent mail)
set smtp_url = "smtps://$my_email@smtp.gmail.com:465/"
set smtp_pass = $imap_pass
unset record

# General
set editor = "nvim"
set sort = reverse-date
set header_cache = "~/.cache/mutt/"
set message_cachedir = "~/.cache/mutt/"
auto_view text/html
alternative_order text/plain text/html

# Gruvbox colors
color normal     color223 default
color status     color223 color239
color indicator  color235 color214
color tree       color108 default
color header     color109 default "^(From|Date|To):"
color header     color214 default "^Subject:"
color quoted     color142 default
color quoted1    color108 default
color signature  color245 default
color attachment color175 default
color error      color167 default
color message    color142 default
color index      color214 default "~N"
color index      color208 default "~F"
color index      color167 default "~D"
EOF
chmod 700 ~/.mutt ~/.cache/mutt
nvim ~/.mutt/muttrc
```

Fill in your address and name at the top, save with `:wq`, then run `mutt`.

mutt keeps unencrypted copies of messages in `~/.cache/mutt`. To avoid that,
delete the `header_cache` and `message_cachedir` lines.

If you lose the uConsole, remove the app password on the same Google page.
Changing your Google password also cancels it. To store a new one, run
`pass insert -f gmail-app`.
