#!/usr/bin/env bash
# Final mix: voice (comp + -16 LUFS) + music bed ducked under voice + SFX tamed (-9 dB, limiter) -> -14 LUFS, peak < -1.5 dBFS.
# usage: scripts/mix_final.sh <outdir> <duration>   (needs outdir/voice.wav music.wav; sfx.wav optional) -> outdir/mix.wav
# DUCK=0: music at ONE steady level the whole video (no dip under speech); song_bed.py already set it to -27 LUFS (~11 LU under the voice)
set -e; O=$1; D=$2; S="$O/sfx.wav"
if [ "${DUCK:-1}" = "0" ]; then MUSIC_CHAIN="[1:a]aresample=48000[md];[vk]anullsink;"   # music.wav is already at a steady -27 LUFS (song_bed.py, linear gain)
  FINAL="volume=1.7dB"        # linear: a dynamic loudnorm here would swell the music in the pauses
else MUSIC_CHAIN="[1:a]aresample=48000,volume=-9dB[m];[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=450[md];"; FINAL="loudnorm=I=-14:TP=-1.5:LRA=11"; fi
if [ ! -f "$S" ]; then S="$O/_silent.wav"; ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t "$D" "$S"; fi
ffmpeg -y -v error -i "$O/voice.wav" -i "$O/music.wav" -i "$S" -filter_complex "\
[0:a]aresample=48000,highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-16:TP=-2:LRA=7,apad=whole_dur=$D,asplit=2[v][vk];\
$MUSIC_CHAIN\
[2:a]aresample=48000,volume=-9dB,alimiter=limit=0.5:level=false,apad=whole_dur=$D[s];\
[v][md][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:$D,$FINAL,alimiter=limit=0.84:level=false,aresample=48000[o]" -map "[o]" -ac 2 "$O/mix.wav"
rm -f "$O/_silent.wav"; ffmpeg -nostats -i "$O/mix.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"
