import requests
from bs4 import BeautifulSoup

def analyze_github(url):

    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers)

    if r.status_code != 200:
        return {"error": "Profile not accessible"}

    soup = BeautifulSoup(r.text, "html.parser")

    score = 0
    strong = []
    weak = []
    improve = []
    projects = []

    # username
    name = soup.select_one(".p-name")
    if name:
        strong.append(f"Name detected: {name.text.strip()}")

    # bio
    bio = soup.select_one(".p-note")
    if bio and bio.text.strip():
        score += 15
        strong.append("Bio present")
    else:
        weak.append("No bio")
        improve.append("Add professional bio")

    # repo count
    repo_tag = soup.select_one('a[href$="?tab=repositories"] span')
    repo_count = int(repo_tag.text.strip()) if repo_tag else 0

    if repo_count >= 10:
        score += 25
        strong.append(f"{repo_count} repos — strong portfolio")
    elif repo_count > 0:
        score += 15
        weak.append(f"Only {repo_count} repos")
        improve.append("Add more projects")
    else:
        weak.append("No repositories")

    # followers
    followers = soup.select_one('a[href$="followers"] span')
    if followers:
        f = int(followers.text.strip().replace(",", ""))
        if f > 50:
            score += 20
            strong.append("Good followers")
        else:
            score += 10

    # pinned repos
    pinned = soup.select(".pinned-item-list-item")
    if len(pinned) >= 3:
        score += 20
        strong.append("Pinned projects present")
    else:
        weak.append("Few pinned repos")
        improve.append("Pin best projects")

    # readme
    readme = soup.find("article")
    if readme:
        score += 20
        strong.append("Profile README exists")
    else:
        weak.append("No profile README")
        improve.append("Create profile README")

    return {
        "score": score,
        "strongPoints": strong,
        "weaknesses": weak,
        "projectFeedback": projects,
        "improvements": improve,
        "recommendations": ["Keep commits active", "Add README to repos"]
    }