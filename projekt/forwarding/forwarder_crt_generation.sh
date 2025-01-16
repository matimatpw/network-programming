#!/bin/sh

set -ex

SERVICE_HOSTNAME=$(hostname -i)

sed -i 's/127.0.0.1/'"$SERVICE_HOSTNAME"'/g' openssl.cnf

openssl genrsa -out forwarder.key 2048

openssl req -new -sha256 -key forwarder.key -subj "/C=PL/O=AnonymousOrganisation" -out forwarder.csr
openssl x509 -req -in forwarder.csr -CA root_ca_forwarder.crt -CAkey root_ca_forwarder.key -CAcreateserial -out forwarder.crt -days 500 -sha256 -extfile openssl.cnf -extensions v3_req
