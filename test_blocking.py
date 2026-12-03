import json
import time
import random
import statistics
from pathlib import Path


INDEX_DIR = Path("index")

DICTIONARY_PATH = INDEX_DIR / "dictionary.json"
BLOCKED_DICTIONARY_PATH = INDEX_DIR / "blocked_dictionary1.json"
BLOCK_INDEX_PATH = INDEX_DIR / "block_index1.json"

BLOCK_PREFIX_LENGTH = 2
TEST_ITERATIONS = 100
RANDOM_SEED = 42


with open(DICTIONARY_PATH, "r", encoding="utf-8") as file:
    dictionary = json.load(file)

with open(BLOCKED_DICTIONARY_PATH, "r", encoding="utf-8") as file:
    blocked_dictionary = json.load(file)

with open(BLOCK_INDEX_PATH, "r", encoding="utf-8") as file:
    block_index = json.load(file)

print("DATA BERHASIL DIMUAT")
print("Total terms:", len(dictionary))
print("Total blocks:", len(blocked_dictionary))


# Pencarian tanpa dictionary blocking
def search_without_blocking(term):

    term = term.lower()

    return dictionary.get(term)


# Pencarian dengan dictionary blocking
def search_with_blocking(term):

    term = term.lower()

    # Menentukan prefix term
    prefix = term[:BLOCK_PREFIX_LENGTH]

    # Mengakses informasi blok
    block_information = block_index.get(prefix)

    if block_information is None:
        return None

    # Memeriksa rentang term dalam blok
    if not (
        block_information["first_term"]
        <= term
        <= block_information["last_term"]
    ):
        return None

    # Mengakses blok yang sesuai
    target_block = blocked_dictionary.get(prefix)

    if target_block is None:
        return None

    # Mencari term dalam blok
    return target_block.get(term)


# Pengujian pencarian term
random.seed(RANDOM_SEED)

existing_terms = list(dictionary.keys())

found_terms = random.sample(
    existing_terms,
    min(100, len(existing_terms))
)

missing_terms = [
    "__term_tidak_ada_001__",
    "__term_tidak_ada_002__",
    "__term_tidak_ada_003__",
    "__term_tidak_ada_004__",
    "__term_tidak_ada_005__"
]

test_terms = found_terms + missing_terms

results = {
    "without_blocking": [],
    "with_blocking": []
}


for _ in range(TEST_ITERATIONS):

    shuffled_terms = test_terms.copy()
    random.shuffle(shuffled_terms)

    for term in shuffled_terms:

        methods = [
            ("without_blocking", search_without_blocking),
            ("with_blocking", search_with_blocking)
        ]

        random.shuffle(methods)

        for method_name, search_function in methods:

            start = time.perf_counter_ns()

            result = search_function(term)

            elapsed = time.perf_counter_ns() - start

            results[method_name].append({
                "found": result is not None,
                "time_ns": elapsed
            })

# Perhitungan metrik performa
def calculate_metrics(data):

    times = [item["time_ns"] for item in data]

    return {
        "total_searches": len(data),
        "successful_searches": sum(item["found"] for item in data),
        "failed_searches": sum(not item["found"] for item in data),
        "average_time_ns": round(statistics.mean(times), 2),
        "median_time_ns": round(statistics.median(times), 2),
        "minimum_time_ns": min(times),
        "maximum_time_ns": max(times)
    }


baseline = calculate_metrics(results["without_blocking"])
blocking = calculate_metrics(results["with_blocking"])


# Menampilkan hasil pengujian performa
print("\nHASIL TANPA DICTIONARY BLOCKING")

for key, value in baseline.items():
    print(f"{key}: {value}")

print("\nHASIL DENGAN DICTIONARY BLOCKING")

for key, value in blocking.items():
    print(f"{key}: {value}")


# Analisis performa
baseline_time = baseline["median_time_ns"]
blocking_time = blocking["median_time_ns"]

speedup = (
    baseline_time / blocking_time
    if blocking_time > 0 else 0
)

improvement = (
    (baseline_time - blocking_time) / baseline_time * 100
    if baseline_time > 0 else 0
)

print("\nANALISIS PERFORMA")
print(f"Speedup: {speedup:.4f}x")
print(f"Perubahan waktu: {improvement:.2f}%")

if speedup > 1:
    print("Dictionary Blocking lebih cepat.")
elif speedup < 1:
    print("Dictionary Blocking lebih lambat.")
else:
    print("Kedua metode memiliki waktu yang sama.")


# Menyimpan hasil pengujian performa ke file JSON
performance_results = {
    "configuration": {
        "prefix_length": BLOCK_PREFIX_LENGTH,
        "test_iterations": TEST_ITERATIONS,
        "number_of_test_terms": len(test_terms),
        "random_seed": RANDOM_SEED
    },
    "without_blocking": baseline,
    "with_blocking": blocking,
    "comparison": {
        "speedup": round(speedup, 6),
        "time_improvement_percent": round(improvement, 4)
    }
}

PERFORMANCE_PATH = INDEX_DIR / "blocking_performance.json"

with open(PERFORMANCE_PATH, "w", encoding="utf-8") as file:
    json.dump(
        performance_results,
        file,
        ensure_ascii=False,
        indent=4
    )

print("\nHasil pengujian disimpan:", PERFORMANCE_PATH)
