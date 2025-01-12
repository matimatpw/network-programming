#!/bin/sh

set -ex

openssl genrsa -out root_ca_forwarder.key 2048
openssl req -x509 -new -nodes -key root_ca_forwarder.key -sha256 -days 1024 -out root_ca_forwarder.crt


rm -f forwarding/root_ca_forwarder.key forwarding/root_ca_forwarder.crt
rm -f client/root_ca_forwarder.crt

cp root_ca_forwarder.key forwarding/root_ca_forwarder.key
cp root_ca_forwarder.crt forwarding/root_ca_forwarder.crt
cp root_ca_forwarder.crt client/root_ca_forwarder.crt
