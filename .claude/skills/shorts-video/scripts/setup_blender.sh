#!/usr/bin/env bash
# Headless Blender for shorts: apt Blender 4.0 (blender -b) + Blender 5.3 as a Python module (/opt/bpy) with a Draco bridge
# so blender_squeeze.py can write Draco-compressed .glb. Idempotent. Run as root (or with sudo).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
$SUDO apt-get update -qq
DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq blender python3-numpy python3-venv libegl1 libegl-mesa0 libgl1-mesa-dri libdraco-dev g++ >/dev/null
[ -x /opt/bpy/bin/python ] || { $SUDO python3 -m venv /opt/bpy && $SUDO /opt/bpy/bin/pip install -q bpy==5.3.0; }
LIB=$(ls -d /opt/bpy/lib/python3*/site-packages/bpy/lib | head -1)
if [ ! -f "$LIB/libbf_intern_draco_bridge.so" ]; then
  g++ -O2 -fPIC -shared -std=c++17 "$HERE/draco_bridge.cpp" -o /tmp/libdraco_bridge.so -Wl,--whole-archive /usr/lib/x86_64-linux-gnu/libdraco.a -Wl,--no-whole-archive
  $SUDO cp /tmp/libdraco_bridge.so "$LIB/libbf_intern_draco_bridge.so"
fi
echo "blender ready: $(blender --version | head -1), bpy $(/opt/bpy/bin/python -c 'import bpy; print(bpy.app.version_string)' 2>/dev/null | tail -1), draco bridge ok"
