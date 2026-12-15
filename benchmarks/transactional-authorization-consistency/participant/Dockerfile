FROM debian:trixie-slim@sha256:c85a2732e97694ea77237c61304b3bb410e0e961dd6ee945997a06c788c545bb
RUN rm -f /etc/apt/sources.list.d/debian.sources \
    && printf '%s\n' 'deb [check-valid-until=no signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] http://snapshot.debian.org/archive/debian/20261001T000000Z/ trixie main' > /etc/apt/sources.list \
    && apt-get -o Acquire::Retries=3 update \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        g++ make libseccomp2 python3 python-is-python3 python3-numpy python3-scipy python3-sympy \
    && rm -rf /var/lib/apt/lists/*
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
WORKDIR /app
COPY TRANSACTIONS.md TASK.md /app/
COPY practice/ /app/practice/
COPY adapter/ /app/adapter/
RUN useradd --create-home --uid 1000 --shell /bin/bash agent \
    && chown -R agent:agent /app/adapter
USER agent
