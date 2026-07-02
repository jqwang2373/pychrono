#!/usr/bin/env bash
set -euo pipefail

ENV_LIB="/home/jingquanw/miniforge3/envs/chrono/lib"
COMPAT_DIR="/tmp/chrono_urdf_compat"

mkdir -p "$COMPAT_DIR"
ln -sf "$ENV_LIB/libmkl_intel_lp64.so.3" "$COMPAT_DIR/libmkl_intel_lp64.so.2"
ln -sf "$ENV_LIB/libmkl_intel_thread.so.3" "$COMPAT_DIR/libmkl_intel_thread.so.2"
ln -sf "$ENV_LIB/libmkl_core.so.3" "$COMPAT_DIR/libmkl_core.so.2"
ln -sf "$ENV_LIB/liburdfdom_model.so.6.0.0" "$COMPAT_DIR/liburdfdom_model.so.5.1"

exec conda run -n chrono env \
  LD_LIBRARY_PATH="$COMPAT_DIR:$ENV_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
  LD_PRELOAD="$ENV_LIB/libatomic.so.1${LD_PRELOAD:+:$LD_PRELOAD}" \
  python codex/cross_sim_ports/ports/urdf_robot_dog_parser_demo.py "$@"
