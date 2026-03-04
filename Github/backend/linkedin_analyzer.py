from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time


# ---------- SAFE FIND HELPERS ----------

def safe_text(driver, by, value):
    try:
        return driver.find_element(by, value).text.strip()
    except:
        return ""

def safe_elements(driver, by, value):
    try:
        return driver.find_elements(by, value)
    except:
        return []


# ---------- MAIN ANALYZER ----------

def analyze_linkedin(url):

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--log-level=3")

    driver = webdriver.Chrome(service=Service("chromedriver.exe"), options=options)

    driver.get(url)
    
    time.sleep(5)

    # scroll page so sections load
    for _ in range(4):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(2)

    # ---------- EXTRACT REAL DATA ----------

    name = safe_text(driver, By.TAG_NAME, "h1")

    headline = safe_text(driver, By.CSS_SELECTOR, "div.text-body-medium")

    about = safe_text(driver, By.XPATH, "//section[.//span[contains(text(),'About')]]")

    skills = safe_elements(driver, By.XPATH, "//section[.//span[contains(text(),'Skills')]]//li")

    experience = safe_elements(driver, By.XPATH, "//section[.//span[contains(text(),'Experience')]]//li")

    education = safe_text(driver, By.XPATH, "//section[.//span[contains(text(),'Education')]]")

    # profile photo detection
    photo = False
    imgs = driver.find_elements(By.TAG_NAME, "img")
    for img in imgs:
        alt = (img.get_attribute("alt") or "").lower()
        if "profile" in alt and "photo" in alt:
            photo = True
            break

    driver.quit()


    # ---------- COUNTS ----------

    skill_count = len(skills)
    exp_count = len(experience)
    about_len = len(about)


    # ---------- SCORING ENGINE ----------

    score = 0
    strong = []
    weak = []
    improve = []


    # NAME
    if name:
        score += 5


    # HEADLINE
    if headline:
        if len(headline) > 80:
            score += 15
            strong.append("Keyword-rich headline")
        elif len(headline) > 40:
            score += 10
            strong.append("Decent headline")
        else:
            score += 5
            weak.append("Headline too short")
            improve.append("Add role + skills + specialization")
    else:
        weak.append("Missing headline")


    # ABOUT
    if about:
        if about_len > 400:
            score += 20
            strong.append("Strong detailed About section")
        elif about_len > 150:
            score += 15
            strong.append("Good About section")
        else:
            score += 8
            weak.append("About section too short")
            improve.append("Add achievements + tools + goals")
    else:
        weak.append("About section missing")
        improve.append("Write professional summary")


    # SKILLS
    score += min(skill_count * 2, 15)

    if skill_count >= 10:
        strong.append("Strong skill section")
    elif skill_count >= 5:
        strong.append("Moderate skill section")
    else:
        weak.append("Very few skills listed")
        improve.append("Add technical + tools + frameworks")


    # EXPERIENCE
    if exp_count >= 3:
        score += 20
        strong.append("Strong experience history")
    elif exp_count == 2:
        score += 15
        strong.append("Good experience")
    elif exp_count == 1:
        score += 8
        weak.append("Limited experience")
        improve.append("Add internships/projects")
    else:
        weak.append("No experience listed")
        improve.append("Add projects or internships")


    # EDUCATION
    if education:
        score += 10
        strong.append("Education present")
    else:
        weak.append("Education section missing")


    # PHOTO
    if photo:
        score += 10
        strong.append("Profile photo increases trust")
    else:
        weak.append("No profile photo")
        improve.append("Add professional photo")


    # ---------- FINAL RATING ----------

    stars = round(score / 20)

    if score >= 85:
        verdict = "Excellent — Recruiter Ready"
    elif score >= 70:
        verdict = "Strong Profile"
    elif score >= 55:
        verdict = "Good but Needs Optimization"
    elif score >= 40:
        verdict = "Needs Improvement"
    else:
        verdict = "Weak Profile"


    # ---------- PROJECT FEEDBACK ----------
    project_feedback = [
        f"Detected Experience Entries: {exp_count}",
        "LinkedIn does not expose project details publicly",
        "Add project links inside Experience section"
    ]


    # ---------- FINAL JSON ----------
    return {
        "score": score,
        "strongPoints": strong,
        "weaknesses": weak,
        "projectFeedback": project_feedback,
        "improvements": improve,
        "recommendations": [verdict]
    }