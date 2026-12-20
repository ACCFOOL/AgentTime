FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN sed -i "s|http://archive.ubuntu.com/ubuntu|http://mirrors.edge.kernel.org/ubuntu|g; s|http://security.ubuntu.com/ubuntu|http://mirrors.edge.kernel.org/ubuntu|g" /etc/apt/sources.list.d/ubuntu.sources && apt-get -o Acquire::CompressionTypes::Order::=xz update && apt-get install -y --no-install-recommends python3 python3-pip python3-venv python-is-python3 r-base r-base-dev curl wget git ca-certificates build-essential libcurl4-openssl-dev libssl-dev libxml2-dev libhdf5-dev pkg-config python3-numpy python3-pandas python3-scipy python3-matplotlib python3-seaborn python3-statsmodels python3-sklearn python3-h5py python3-openpyxl python3-tables r-cran-data.table r-cran-ggplot2 r-cran-dplyr r-cran-tidyr r-cran-readr r-cran-readxl r-cran-pheatmap r-cran-hdf5r r-bioc-limma r-bioc-edger r-bioc-deseq2 r-bioc-rhdf5 && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/analysis && /opt/analysis/bin/pip install --no-cache-dir numpy pandas scipy matplotlib seaborn statsmodels scikit-learn h5py openpyxl tables anndata scanpy && /opt/analysis/bin/pip check
ENV PATH="/opt/analysis/bin:$PATH"
WORKDIR /app
