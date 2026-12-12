from feeds.feed import Feed
from posts.redditpost import RedditPost
from util.loghelper import log
from util.reddithelper import reddit_helper

import json
import requests
import calendar
import re
import os

class RedditFeed(Feed):
    def __init__(self, url: str):
        self.subreddit = re.search(r"reddit\.com/r/([^/]+)/", url).group(1)
        url = f"https://oauth.reddit.com/r/{self.subreddit}/.json"
        super().__init__(url)

    def fetch_feed(self):
        self.feed = reddit_helper.get_subreddit_new_posts(self.subreddit)
        
    def fetch_new_entries(self, after: float, before: float):
        if not self.feed:
            self.fetch_feed()

        # save the last few entries to a file
        def write_prev_file(fname, ids):
            with open(fname, "w", encoding="utf-8") as f:
                f.write("\n".join(ids[:128]))

        # get the path for the feed
        prev_path = os.path.join(os.getcwd(), self.subreddit + ".csv")
        entry_ids = list(map(lambda entry: entry["id"], self.feed))

        # create previous file if its missing
        if not os.path.exists(prev_path):
            write_prev_file(prev_path, entry_ids)
            log.info(f"Created previous feed file at {prev_path}")
            return
        
        # read previous entries
        prev_entry_ids = []
        with open(prev_path, "r", encoding="utf-8") as f:
            prev_entry_ids = list(map(lambda line: line.strip(), f.readlines()))

        # combine current and previous entries
        entry_ids = entry_ids + prev_entry_ids
        entry_ids = list(dict.fromkeys(entry_ids))
        write_prev_file(prev_path, entry_ids)

        # filter new entries
        self.entries = filter(lambda entry: entry["id"] not in prev_entry_ids, self.feed)
        self.entries = sorted(self.entries, key=lambda entry: entry["created"])

        for entry in self.entries:
            log.info(f"New post at {entry['created']} - {entry['title']}")

    def get_posts(self) -> list[RedditPost]:
        return list(map(lambda entry: RedditPost("https://redd.it/" + entry["id"]), self.entries))