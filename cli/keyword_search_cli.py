import argparse
import json
from pathlib import Path
import string

from nltk.stem import PorterStemmer


def clean_text(text: str, translator: dict[int, int]) -> str:
    """Lowercase and strip punctuation consistently."""
    return text.lower().translate(translator).strip()


def load_stopwords(path: Path, translator: dict[int, int]) -> list[str]:
    """Load stopwords with .read().splitlines() and preprocess them once."""
    with open(path, "r", encoding="utf-8") as sw_file:
        raw_stopwords = sw_file.read().splitlines()

    cleaned_stopwords: list[str] = []
    for word in raw_stopwords:
        cleaned = clean_text(word, translator)
        if cleaned and cleaned not in cleaned_stopwords:
            cleaned_stopwords.append(cleaned)
    return cleaned_stopwords


def preprocess_tokens(
    text: str,
    stopwords: set[str],
    translator: dict[int, int],
    stemmer: PorterStemmer,
) -> list[str]:
    """Clean, remove stopwords, and stem tokens with PorterStemmer."""
    tokens = clean_text(text, translator).split()
    filtered = [tok for tok in tokens if tok not in stopwords]
    return [stemmer.stem(tok) for tok in filtered]


def main() -> None:
    data_file = Path(__file__).resolve().parent.parent / "data" / "movies.json"
    with open(data_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    translator = str.maketrans("", "", string.punctuation + "’‘“”")

    stopword_file = Path(__file__).resolve().parent.parent / "data" / "stopwords.txt"
    stopwords_list = load_stopwords(stopword_file, translator)
    stopwords_set = set(stopwords_list)

    stemmer = PorterStemmer()

    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using keywords")
    search_parser.add_argument("query", type=str, help="Search query")

    args = parser.parse_args()

    match args.command:
        case "search":
            query_tokens = preprocess_tokens(
                args.query, stopwords_set, translator, stemmer
            )

            results = []
            seen_keys = set()

            for movie in data["movies"]:
                title = movie["title"]
                title_tokens = preprocess_tokens(
                    title, stopwords_set, translator, stemmer
                )

                matched = any(
                    q_tok in t_tok
                    for q_tok in query_tokens
                    for t_tok in title_tokens
                )

                if matched:
                    movie_key = movie.get("id", title)
                    if movie_key not in seen_keys:
                        seen_keys.add(movie_key)
                        results.append(movie)

            print(f"Searching for: {args.query}")
            for index, movie in enumerate(results[:5], start=1):
                print(f"{index}. {movie['title']}")
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()