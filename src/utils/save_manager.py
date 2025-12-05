import json
import os

class SaveManager:
    def __init__(self):
        self.save_file = "save_data.json"
        self.default_save_data = {
            "high_score": 0,
            "unlocked_skins": {
                "red_bird": True,  # 默认解锁
                "blue_bird": False,
                "yellow_bird": False
            },
            "unlocked_backgrounds": {
                "day": True,  # 默认解锁
                "night": False
            },
            "unlocked_pipes": {
                "green": True,  # 默认解锁
                "red": False
            },
            "current_skin": "red_bird",
            "current_background": "day",
            "current_pipe": "green"
        }
        self.save_data = self.load_save_data()

    def load_save_data(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self.default_save_data
        else:
            return self.default_save_data

    def save(self):
        try:
            with open(self.save_file, "w") as f:
                json.dump(self.save_data, f, indent=4)
        except IOError:
            print("Error saving game data")

    def get_high_score(self):
        return self.save_data.get("high_score", 0)

    def set_high_score(self, score):
        if score > self.save_data["high_score"]:
            self.save_data["high_score"] = score
            self.save()
            return True  # 返回是否打破记录
        return False

    def is_skin_unlocked(self, skin_name):
        return self.save_data["unlocked_skins"].get(skin_name, False)

    def unlock_skin(self, skin_name):
        if not self.is_skin_unlocked(skin_name):
            self.save_data["unlocked_skins"][skin_name] = True
            self.save()

    def get_current_skin(self):
        return self.save_data["current_skin"]

    def set_current_skin(self, skin_name):
        if self.is_skin_unlocked(skin_name):
            self.save_data["current_skin"] = skin_name
            self.save()

    def is_background_unlocked(self, background_name):
        return self.save_data["unlocked_backgrounds"].get(background_name, False)

    def unlock_background(self, background_name):
        if not self.is_background_unlocked(background_name):
            self.save_data["unlocked_backgrounds"][background_name] = True
            self.save()

    def get_current_background(self):
        return self.save_data["current_background"]

    def set_current_background(self, background_name):
        if self.is_background_unlocked(background_name):
            self.save_data["current_background"] = background_name
            self.save()

    def is_pipe_unlocked(self, pipe_name):
        return self.save_data["unlocked_pipes"].get(pipe_name, False)

    def unlock_pipe(self, pipe_name):
        if not self.is_pipe_unlocked(pipe_name):
            self.save_data["unlocked_pipes"][pipe_name] = True
            self.save()

    def get_current_pipe(self):
        return self.save_data["current_pipe"]

    def set_current_pipe(self, pipe_name):
        if self.is_pipe_unlocked(pipe_name):
            self.save_data["current_pipe"] = pipe_name
            self.save()

    def check_unlocks(self, score):
        """根据分数检查并解锁新内容"""
        if score > 50 and not self.is_skin_unlocked("blue_bird"):
            self.unlock_skin("blue_bird")
        if score > 100 and not self.is_skin_unlocked("yellow_bird"):
            self.unlock_skin("yellow_bird")
        if score > 100 and not self.is_background_unlocked("night"):
            self.unlock_background("night")
        if score > 150 and not self.is_pipe_unlocked("red"):
            self.unlock_pipe("red")
