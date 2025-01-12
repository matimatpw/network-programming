FROM python:3

WORKDIR /app
COPY forwarding.py .
COPY forwarder_crt_generation.sh .
COPY root_ca_forwarder.crt .
COPY root_ca_forwarder.key .
COPY openssl.cnf .
COPY run.sh .

ENTRYPOINT ["bash", "run.sh"]
