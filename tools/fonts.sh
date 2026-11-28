#!/bin/sh
# Fonts for 'Bara di Bawah Gambut' (SIL OFL 1.1; licences saved beside them in fonts/)
# usage: sh tools/fonts.sh <project folder>
set -e
F="$1/fonts"
mkdir -p "$F"
G=https://github.com/google/fonts/raw/main/ofl
curl -sfL -o "$F/Kalam-Bold.ttf" "$G/kalam/Kalam-Bold.ttf"
curl -sfL -o "$F/OFL-kalam.txt" "$G/kalam/OFL.txt"
curl -sfL -o "$F/PatrickHand-Regular.ttf" "$G/patrickhand/PatrickHand-Regular.ttf"
curl -sfL -o "$F/OFL-patrickhand.txt" "$G/patrickhand/OFL.txt"
echo "fonts ok"
