import requests
import re
import matplotlib.pyplot as plt
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


def download_text(url):
    response = requests.get(url)
    response.raise_for_status()
    return response.text

def map_function(chunk):
    words = re.findall(r'\b\w+\b', chunk.lower())
    return Counter(words)

def reduce_function(counters):
    total = Counter()
    for counter in counters:
        total.update(counter)
    return total

def mapreduce_word_count(text, num_threads=4):
    chunk_size = len(text) // num_threads
    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        mapped = list(executor.map(map_function, chunks))

    reduced = reduce_function(mapped)
    return reduced

def visualize_top_words(counter, top_n=10):
    most_common = counter.most_common(top_n)
    words, frequencies = zip(*most_common)

    plt.figure(figsize=(10, 6))
    plt.barh(words, frequencies, color='skyblue')
    plt.xlabel('Frequency')
    plt.ylabel('Words')
    plt.title(f'Top {top_n} Most Frequent Words')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    url = "https://www.gutenberg.org/files/2600/2600-0.txt"  # Приклад: "Війна і мир" Л. Толстого
    text = download_text(url)

    word_counts = mapreduce_word_count(text, num_threads=8)

    visualize_top_words(word_counts, top_n=10)
