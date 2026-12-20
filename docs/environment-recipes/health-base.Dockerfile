FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash ca-certificates curl wget util-linux jq openslide-tools libopenslide0 libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pandas==3.0.1 pyarrow==23.0.1 duckdb==1.5.2 numpy==2.4.2 pyyaml==6.0.3 imagecodecs pillow requests tifffile openslide-python remotezip
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /workspace
