read_meta <- function(meta_file) {
    metadata <- read.csv(meta_file)
    dim(metadata)
    metadata <- metadata[!duplicated(metadata), ]
    dim(metadata)
    return(metadata)
}

read_counts <- function(counts_file, metadata) {
    library(rhdf5)
    gene_counts <- h5read(counts_file, "gene_counts")
    genes  <- h5read(counts_file, ".gene_counts_dimnames/1")
    samples <- h5read(counts_file, ".gene_counts_dimnames/2")
    rownames(gene_counts) <- genes
    colnames(gene_counts) <- samples
    gene_counts <- gene_counts[, as.character(metadata$sample_id)]
    dim(gene_counts)
    return(gene_counts)
}

filter_genes <- function(counts, threshold = 3) {
    keep_genes <- rowSums(counts >= 4) >= threshold
    filtered_counts <- counts[keep_genes, ]
    return(filtered_counts)
}


find_outliers <- function(data, meta) {
  meta$is_outlier <- FALSE
  conditions <- paste(meta$cell_line, meta$compound, meta$compound_concentration,meta$percent_volume_dmso, sep = "|")
  unique_condition <- unique(conditions)
  print(paste("how many conditions:", length(unique_condition)))
  
  for (cond in unique_condition) {
    samples_in_cond <- meta$sample_id[conditions == cond]
    samples_in_cond <- as.character(samples_in_cond)
    print(cond)
    if (length(samples_in_cond) < 3) next # Need at least 3 for IQR logic
    
    # Calculate pairwise Euclidean distances
    #dim(data[, samples_in_cond])
    dist_matrix <- as.matrix(dist(t(data[, samples_in_cond])))
    mean_dists <- rowMeans(dist_matrix)
    
    # IQR logic: mean distance > 1.5 * IQR
    iqr_val <- IQR(mean_dists)
    upper_bound <- quantile(mean_dists, 0.75) + 1.5 * iqr_val
    
    outliers <- names(mean_dists[mean_dists > upper_bound])
    meta$is_outlier[meta$sample_id %in% outliers] <- TRUE
  }
  #print(head(meta), width = 1000)
  return(meta)
}

filter_samples <- function(counts, metadata) {
    # 2. VOOM NORMALIZATION & OUTLIER DETECTION
    # The paper uses Voom-normalized log2(CPM+0.5) for outlier detection
    #library(DESeq2)
    library(dplyr)
    library(edgeR)
    library(limma)
    dge <- DGEList(counts = counts)
    dge <- calcNormFactors(dge)
    v <- voom(dge, design = NULL, plot = FALSE)
    log_cpm <- v$E # Extract log2(CPM+0.5) values

    metadata_with_outliers <- find_outliers(log_cpm, metadata)
    #print(head(metadata_with_outliers), width = 1000)
    clean_metadata <- filter(metadata_with_outliers, !is_outlier)
    #clean_metadata <- dplyr::filter(metadata_with_outliers, !.data$is_outlier)
    clean_counts <- counts[, as.character(clean_metadata$sample_id)]
    dim(clean_counts)
    return(list(counts = clean_counts, metadata = clean_metadata))
}

read_and_process_data <- function(meta_file, counts_file) {
    metadata <- read_meta(meta_file)
    gene_counts <- read_counts(counts_file, metadata)
    gene_counts <- filter_genes(gene_counts, threshold = 3)
    clean_counts_and_meta <- filter_samples(gene_counts, metadata)
    return(clean_counts_and_meta)
}