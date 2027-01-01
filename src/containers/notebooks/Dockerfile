# JupyterLab con los notebooks de práctica del curso (imagen eco-notebooks).
#
# Los notebooks NO se copian a la imagen: se montan de solo lectura en
# /opt/curso/notebooks y el entrypoint los copia a /home/curso/practica, que se
# monta desde ./practica del repositorio. Así el trabajo del alumno sobrevive a
# reinicios y los originales de notebooks/ nunca se modifican.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

COPY src/containers/notebooks/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && rm /tmp/requirements.txt

# JupyterLab en español por omisión
COPY src/containers/notebooks/overrides.json /usr/local/share/jupyter/lab/settings/overrides.json
COPY src/containers/notebooks/entrypoint.py /usr/local/bin/entrypoint.py

# Usuario sin privilegios con el UID del anfitrión, para que los archivos que se
# crean en ./practica sean tuyos (make build_notebooks pasa tu UID).
ARG UID=1000
RUN useradd --no-log-init -l -m -u ${UID} curso \
    && mkdir -p /home/curso/practica \
    && chown curso:curso /home/curso/practica

USER curso
WORKDIR /home/curso/practica
EXPOSE 8888
ENTRYPOINT ["python", "/usr/local/bin/entrypoint.py"]
