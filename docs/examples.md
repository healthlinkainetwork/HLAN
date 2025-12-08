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
```

Structured outputs include summary rows when `--summary` is provided and can
embed a `metadata` block when `--include-metadata` is set.
