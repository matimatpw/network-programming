#!/bin/sh

tc qdisc add dev eth0 root netem delay 200ms 500ms loss 50%

exec python3 client.py $1 $2