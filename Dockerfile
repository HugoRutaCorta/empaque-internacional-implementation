# syntax=docker/dockerfile:1.7
FROM python:3.11-slim-bookworm

ENV LANG=C.UTF-8 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        gosu \
        libffi-dev \
        libjpeg62-turbo-dev \
        libldap2-dev \
        liblcms2-dev \
        libpq-dev \
        libsasl2-dev \
        libssl-dev \
        libtiff-dev \
        libwebp-dev \
        libxml2-dev \
        libxslt1-dev \
        node-less \
        npm \
        postgresql-client \
        zlib1g-dev \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 101 --shell /bin/bash odoo

COPY --from=odoo_source requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY --from=odoo_source addons /opt/odoo/addons
COPY --from=odoo_source odoo /opt/odoo/odoo
COPY --from=odoo_source odoo-bin /opt/odoo/odoo-bin
COPY odoo.conf /etc/odoo/odoo.conf
COPY addons /opt/project-addons

CMD ["python3", "/opt/odoo/odoo-bin", "-c", "/etc/odoo/odoo.conf"]

