# Образ hw6 (Python 3.12, Java, PySpark 4.3.0, PyIceberg) из ДЗ 6 + JupyterLab + Graphviz
FROM hw6
RUN apt-get update \
 && apt-get install -y --no-install-recommends graphviz fonts-dejavu-core \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir jupyterlab==4.4.5 ipykernel==6.29.5 graphviz==0.21
WORKDIR /app
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--IdentityProvider.token="]
