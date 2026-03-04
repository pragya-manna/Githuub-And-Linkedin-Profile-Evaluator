from flask import Flask,request,jsonify
from flask_cors import CORS

from github_analyzer import analyze_github
from linkedin_analyzer import analyze_linkedin

app=Flask(__name__)
CORS(app)

@app.route("/analyze",methods=["POST"])
def analyze():

    data=request.json
    url=data["url"]
    type=data["type"]

    if type=="github":
        result=analyze_github(url)

    elif type=="linkedin":
        result=analyze_linkedin(url)

    else:
        result={"error":"Unknown type"}

    return jsonify(result)

if __name__=="__main__":
    app.run(port=5000)