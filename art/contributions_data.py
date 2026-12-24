"""Asks GitHub for every contribution of a user so far, and keeps the answer in contributions.json."""
import json
import os
import sys
import urllib.request
from pathlib import Path

FILE = Path(__file__).parent / "contributions.json"


def ask(query, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "content-type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors") or not answer["data"]["user"]:
        sys.exit(f"GitHub gave no contributions: {answer}")
    return answer["data"]["user"]


CALENDAR = """contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }"""
login = sys.argv[1]
user = ask(
    """query ($login: String!) { user(login: $login) { createdAt
      pullRequests { totalCount } merged: pullRequests(states: MERGED) { totalCount }
      issues { totalCount }
      repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { totalCount }
      repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST], includeUserRepositories: false) { totalCount }
      contributionsCollection { contributionYears %s } } }""" % CALENDAR,
    login=login,
)
years = {}
for year in sorted(user["contributionsCollection"]["contributionYears"]):
    one = ask(
        """query ($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
          contributionsCollection(from: $from, to: $to) { totalCommitContributions totalPullRequestContributions
            totalPullRequestReviewContributions totalIssueContributions restrictedContributionsCount %s } } }""" % CALENDAR,
        login=login, **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"},
    )["contributionsCollection"]
    calendar = one.pop("contributionCalendar")
    years[year] = {
        "total": calendar["totalContributions"], **one,
        "days": {d["date"]: d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"] if d["contributionCount"]},
    }
FILE.write_text(
    json.dumps(
        {
            "since": user["createdAt"][:10],
            "pullRequests": user["pullRequests"]["totalCount"], "merged": user["merged"]["totalCount"],
            "issues": user["issues"]["totalCount"], "repositories": user["repositories"]["totalCount"],
            "contributedTo": user["repositoriesContributedTo"]["totalCount"], "years": years,
        },
        indent=1,
    )
    + "\n"
)
