# CLI end-to-end examples

These examples show how to combine the CLI options that now ship with the
project. Replace file paths with your own as needed.

## Combine stopwords, stemming, and n-grams
```bash
hlan-text --stopword-file config/stopwords.txt \
         --stopword-dir config/extra_lists \
         --stem \
         --ngrams 2 \
         "Walking walked walks through forests"
```

Outputs bigram frequencies with stopwords removed, tokens stemmed, and sorted
by descending frequency.

## Machine-readable formats
```bash
# JSON with a short summary and metadata
hlan-text --output json --summary --include-metadata "alpha beta beta"

# CSV for spreadsheets or quick parsing
hlan-text --output csv --use-default-stopwords --top 3 --input-file notes.txt

# TSV combining stopwords from disk, stemming, and lemmatization
hlan-text --output tsv --stopword-file config/stopwords.txt --stem --lemmatize "dogs and women running"

# JSON with preset stopwords and downloadable lists
hlan-text --output json --stopword-preset extended --stopword-url https://example.com/stop.txt --stopword-cache-dir .cache/stopwords "alpha and beta"

# Domain-specific presets with enforced schemas
hlan-text --output csv --stopword-preset tech --include-metadata "API service architecture services"

# Inspect schema details or available stopword presets
hlan-text --describe-schema
hlan-text --list-stopword-presets

# Write TSV to disk and keep stdout clean
hlan-text --output tsv --output-file results.tsv --summary "alpha beta beta"

# Process large files without loading everything into memory
hlan-text --stream --input-file ./data/sample_corpus.txt --stopword-preset minimal --summary --output tsv

# Apply defaults from a TOML config file
# [defaults]
# stopword_preset = ["tech"]
# summary = true
hlan-text --config ~/.config/hlan/config.toml "API service architecture services"
```

Structured outputs include summary rows when `--summary` is provided and can
embed a `metadata` block when `--include-metadata` is set.

### JSON/CSV/TSV schema
- `summary`: list of objects with `section`, `token`, `count` fields (sections are `summary` or `summary_top`).
- `frequencies`: list of objects with `section`, `token`, `count` ordered by descending frequency then token.
- `metadata` (when `--include-metadata` is set): keys include `schema_version`, `input`, `ngrams`, `stem`, `lemmatize`, `stopword_count`, `stopword_sources`, `stopword_presets`, `stopword_urls`, `summary`, `top`, `output_format`, `tokens_total`, `tokens_unique`, `stream`, `config_path`, and `stopword_cache_dir` (schema version 1.1).
- CSV/TSV outputs flatten the same structure with a header row `section,token,count` (or tab-delimited), metadata rows prefixed with `meta`, summary rows labeled `summary`/`summary_top`, and frequency rows labeled `frequency`. Field order is enforced to match the schema so downstream parsers can rely on stable columns. Use `--describe-schema` to print the authoritative field ordering.
