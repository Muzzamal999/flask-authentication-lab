
from flask import Flask, render_template_string
import requests
import requests_cache
from collections import Counter

requests_cache.install_cache(
    "crime_api_cache",
    backend="sqlite",
    expire_after=36000
)

app = Flask(__name__)

LAT = "51.5074"
LNG = "-0.1278"
DATE = "2025-10"

@app.route("/")
def home():
    url = (
        "https://data.police.uk/api/crimes-street/"
        f"all-crime?lat={LAT}&lng={LNG}&date={DATE}"
    )

    response = requests.get(url, timeout=30)
    response.raise_for_status()
    crimes = response.json()

    categories = Counter(c["category"] for c in crimes)

    outcomes = Counter(
        c["outcome_status"]["category"]
        if c.get("outcome_status")
        else "No outcome recorded"
        for c in crimes
    )

    html = """
    <h1>UK Police Crime Statistics</h1>
    <h3>Location: London | Date: {{ date }}</h3>
    <h2>Total Incidents: {{ total }}</h2>

    <h2>Crime Categories</h2>
    <ul>
    {% for name, count in categories %}
      <li>{{ name }}: {{ count }}</li>
    {% endfor %}
    </ul>

    <h2>Crime Outcomes</h2>
    <ul>
    {% for name, count in outcomes %}
      <li>{{ name }}: {{ count }}</li>
    {% endfor %}
    </ul>
    """

    return render_template_string(
        html,
        date=DATE,
        total=len(crimes),
        categories=categories.most_common(),
        outcomes=outcomes.most_common()
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
