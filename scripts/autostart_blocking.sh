#!/bin/bash
logger "Running Autostart_Blocking script" &
#rotate screen correctly
# (the built-in screen is DSI-1 on some setups and DSI-2 on others)
output=$(xrandr | awk '/^DSI[^ ]* connected/ {print $1; exit}')
[ -n "$output" ] && xrandr --output "$output" --rotate right

