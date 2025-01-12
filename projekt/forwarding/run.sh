#!/bin/sh

./forwarder_crt_generation.sh

python3 forwarding.py "$@"