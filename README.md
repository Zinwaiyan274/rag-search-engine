# RAG Search Engine
## Still working not finish yet
A command-line search engine for a movie dataset. It currently does keyword search over movie titles. It is meant to grow into a retrieval-augmented generation (RAG) pipeline.

## Requirements

- Python 3.14 or later (pinned in `.python-version`)
- [uv](https://docs.astral.sh/uv/) for dependency management
- [NLTK](https://www.nltk.org/) 3.9.1, installed automatically by uv

## Setup

```bash
uv sync
```

### Data files

The `data/` directory is git-ignored, so you must provide these files yourself:

| File | Description |
| --- | --- |
| `data/movies.json` | The movie dataset (see format below) |
| `data/stopwords.txt` | One stopword per line, e.g. `a`, `about`, `the` |

`movies.json` must have this shape:

```json
{
  "movies": [
    {
      "id": 1,
      "title": "Kaakha..Kaakha: The Police",
      "description": "A badly injured Anbuselvan ..."
    }
  ]
}
```

Only `title` is required for search. `id` is used to remove duplicate results; if it is missing, the title is used instead.

## Usage

```bash
uv run cli/keyword_search_cli.py search "<query>"
```

Example:

```console
$ uv run cli/keyword_search_cli.py search "the bear"
Searching for: the bear
1. Bear
2. Brother Bear
3. The Little Polar Bear 2: The Mysterious Island
4. Care Bears Nutcracker Suite
5. The Care Bears Movie
```

Run without a command (or with `-h`) to see help:

```bash
uv run cli/keyword_search_cli.py --help
```

## How search works

The query and every movie title go through the same preprocessing steps:

1. **Clean**: lowercase the text and remove punctuation, including curly quotes (`’ ‘ “ ”`).
2. **Tokenize**: split the text on whitespace.
3. **Remove stopwords**: drop any token listed in `data/stopwords.txt`. The stopwords are cleaned the same way.
4. **Stem**: reduce each token to its root with NLTK's `PorterStemmer` (e.g. `bears` → `bear`).

A movie matches if **any** query token is a **substring** of **any** title token. For example, the query token `bear` matches the title token `bear` and also `bearing`.

Results:

- Duplicates are removed by movie `id`.
- Results keep the order they have in `movies.json`. There is no relevance ranking yet.
- Only the first **5** matches are printed.

## Project structure

```
rag-search-engine/
├── cli/
│   └── keyword_search_cli.py   # Keyword search CLI
├── data/                       # Dataset and stopwords (git-ignored)
│   ├── movies.json
│   └── stopwords.txt
├── pyproject.toml
├── uv.lock
└── README.md
```

### Functions in `cli/keyword_search_cli.py`

| Function | Purpose |
| --- | --- |
| `clean_text(text, translator)` | Lowercase the text and strip punctuation |
| `load_stopwords(path, translator)` | Read, clean, and remove duplicates from the stopword list |
| `preprocess_tokens(text, stopwords, translator, stemmer)` | Clean, tokenize, remove stopwords, and stem the text |
| `main()` | Load the data, parse arguments, and run the search |

## Limitations

- Only titles are searched; descriptions are ignored.
- Every title is preprocessed again on every search, because there is no index yet.
- Substring matching can return loose matches (e.g. `art` matches `heart`).
- There is no scoring or ranking, and the 5-result limit is hard-coded.
