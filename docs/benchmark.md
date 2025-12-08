# Benchmarking helper

Use the lightweight benchmarking helper to get a rough sense of throughput on sample corpora before optimizing further.

## Quick start
1. Prepare a UTF-8 text file (e.g., `data/sample.txt`).
2. Run the script:
   ```bash
   python scripts/benchmark.py data/sample.txt
   ```
3. The script reports elapsed time and tokens-per-second for both word and trigram analysis with and without stopwords.

## Notes
- The helper relies only on the built-in analyzers (no extra dependencies).
- For reproducibility, run on stable hardware and consider pinning CPU frequency governors.
- Extend the script with additional scenarios (lemmatization, custom stopwords) as new capabilities land.

## Sample results
Running against `data/sample_corpus.txt` on the reference container produced:

```
Benchmarking data/sample_corpus.txt (450 chars)
words: 0.0001s (420,816 tokens/sec, 53 unique)
words + stopwords: 0.0001s (376,404 tokens/sec, 49 unique)
trigrams: 0.0001s (421,747 tokens/sec, 55 unique)
```

Use these numbers only as a rough baseline; longer corpora or different hardware will change the ratios.
