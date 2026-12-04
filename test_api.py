
import requests
from pprint import pprint

date = "2025-10"

url = (
    "https://data.police.uk/api/crimes-street/"
    f"all-crime?lat=51.5074&lng=-0.1278&date={date}"
)

response = requests.get(url, timeout=20)

if not response.ok:
    print("API Error:", response.status_code)
    exit()

crimes = response.json()
print("Total incidents:", len(crimes))

print("\nFirst 3 records:")
pprint(crimes[:3])

# Get category names
categories_url = (
    f"https://data.police.uk/api/crime-categories?date={date}"
)
import time

for attempt in range(5):
    category_response = requests.get(categories_url, timeout=30)

    if category_response.ok:
        break

    print("Category API retry:", attempt + 1)
    time.sleep(3)

category_response.raise_for_status()
category_response.raise_for_status()

category_names = {
    item["url"]: item["name"]
    for item in category_response.json()
}

# Category statistics
category_stats = {}

for crime in crimes:
    category = crime["category"]
    category_stats[category] = category_stats.get(category, 0) + 1

print("\n--- CRIME CATEGORY STATISTICS ---")

for category, count in sorted(
    category_stats.items(), key=lambda x: x[1], reverse=True
):
    print(category_names.get(category, category), count)

if category_stats:
    highest = max(category_stats, key=category_stats.get)
    print("Highest category:", category_names.get(highest, highest),
          category_stats[highest])

print("Total counted:", sum(category_stats.values()))

# Outcome statistics
outcome_stats = {"No outcome recorded": 0}

for crime in crimes:
    outcome = crime.get("outcome_status")

    if not outcome:
        outcome_stats["No outcome recorded"] += 1
    else:
        name = outcome["category"]
        outcome_stats[name] = outcome_stats.get(name, 0) + 1

print("\n--- OUTCOME STATISTICS ---")

for outcome, count in sorted(
    outcome_stats.items(), key=lambda x: x[1], reverse=True
):
    print(outcome, count)

if outcome_stats:
    highest_outcome = max(outcome_stats, key=outcome_stats.get)
    print("Most frequent outcome:", highest_outcome,
          outcome_stats[highest_outcome])

total = len(crimes)
no_outcome = outcome_stats["No outcome recorded"]

if total:
    print("No outcome percentage:", round(no_outcome / total * 100, 2), "%")

