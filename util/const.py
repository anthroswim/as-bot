import os
import json
from dotenv import load_dotenv


# save jsons
def save_json(jsonname: str, jdata):
    with open(f"{jsonname}", "w+") as outpoot:
        json.dump(jdata, outpoot, sort_keys=True, indent=4)


# load jsons
def load_json(jsonname: str, default = {}) -> dict:
    if not os.path.exists(f"{jsonname}"):
        return default
    with open(f"{jsonname}", "r") as inpoot:
        return json.load(inpoot)

CONFPATH = "./conf.json"
conf = {}

def load_conf():
    global conf
    conf = load_json(CONFPATH)

def save_conf():
    save_json(CONFPATH, conf)


# init
load_dotenv()

# load config
if not os.path.exists("./conf.json"):
    raise FileNotFoundError("conf.json not found")
load_conf()

ASDEBUG = conf["debug"]
DEV = conf["dev"]
SUBREDDIT = conf["subreddit"]
