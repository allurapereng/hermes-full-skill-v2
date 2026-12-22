#!/bin/bash
# sapu.sh — pembungkus tipis: satu putaran sapu dunia lalu status
set -e
python3 /root/ladang-dana/sapu_dunia.py --sekali --per-rantai "${1:-150}"
python3 /root/ladang-dana/sapu_dunia.py --status
