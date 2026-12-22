#!/bin/bash
# vnc_stack.sh — nyalakan (idempoten) layar VPS: Xvfb → x11vnc → websockify → noVNC.
# Pakai: DISPLAY_NUM=:99 GEO=1440x900x24 WEB_PORT=6080 bash vnc_stack.sh
# Ambang: semua komponen di-bind ke 127.0.0.1; publikasi ke tailnet/SSH tunnel dilakukan di luar skrip.
set -u
DISPLAY_NUM="${DISPLAY_NUM:-:99}"
GEO="${GEO:-1440x900x24}"
RFB_PORT="${RFB_PORT:-5900}"
WEB_PORT="${WEB_PORT:-6080}"
LOG="${LOG:-/tmp/vnc.log}"
WITH_XTERM="${WITH_XTERM:-1}"

hidup() { ps -eo args | grep -F "$1" | grep -v grep >/dev/null; }

if ! hidup "Xvfb $DISPLAY_NUM"; then
  setsid /usr/bin/Xvfb "$DISPLAY_NUM" -screen 0 "$GEO" -nolisten tcp >>"$LOG" 2>&1 &
  sleep 1
  echo "$(date -u +%FT%TZ) Xvfb $DISPLAY_NUM" >>"$LOG"
fi

if ! hidup "x11vnc -display $DISPLAY_NUM"; then
  setsid /usr/bin/x11vnc -display "$DISPLAY_NUM" -rfbport "$RFB_PORT" -localhost -forever -shared -nopw -quiet >>"$LOG" 2>&1 &
  sleep 1
  echo "$(date -u +%FT%TZ) x11vnc $RFB_PORT" >>"$LOG"
fi

if ! hidup "websockify"; then
  setsid /usr/bin/websockify --web=/usr/share/novnc "127.0.0.1:$WEB_PORT" "127.0.0.1:$RFB_PORT" >>"$LOG" 2>&1 &
  sleep 1
  echo "$(date -u +%FT%TZ) websockify $WEB_PORT" >>"$LOG"
fi

# Jendela terminal supaya layar tidak hitam kosong (berguna untuk "cek isi VPS").
if [ "$WITH_XTERM" = "1" ] && ! hidup "xterm -display $DISPLAY_NUM"; then
  setsid /usr/bin/xterm -display "$DISPLAY_NUM" -geometry 120x32+20+20 -fa Monospace -fs 11 \
    -bg '#101418' -fg '#d8e0e8' -e bash -lc 'echo "$(hostname) - $(date -u)"; exec bash' >>"$LOG" 2>&1 &
  sleep 1
  echo "$(date -u +%FT%TZ) xterm" >>"$LOG"
fi
