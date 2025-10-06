import json
import random

import requests


class Proxy:
    def __init__(self, api):
        self.__used_proxies = []
        self.__api = api

    def get(self):
        req = requests.get(self.__api)
        if req.status_code == 200:
            req = json.loads(req.content)
            ip = None
            while True:
                ip = random.choice(req)
                if ip in self.__used_proxies:
                    continue
                self.__used_proxies.append(ip)
                break
            return ip
        return None
