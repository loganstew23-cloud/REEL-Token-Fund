# pv.sh <in.jpg> <out.png> [w h]: the LOWRES post (glow, vignette, 6-bit colour, nearest x2) at preview size
W=${3:-540}; H=${4:-960}
ffmpeg -v error -y -i "$1" -filter_complex "[0]format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/1',gblur=sigma=9[g];[a][g]blend=all_mode=screen:all_opacity=0.55,vignette=PI/5,lutrgb=r='bitand(val\,252)':g='bitand(val\,252)':b='bitand(val\,252)',scale=${W}:${H}:flags=neighbor,format=rgb24" "$2"
