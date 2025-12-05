import json
import os

class SaveManager:
    def __init__(self):
        self.save_file = "save_data.json"
        self.default_data = {
            "high_score": 0,
            "unlocked_players": [0],  # 默认解锁红鸟
            "unlocked_backgrounds": [0],  # 默认解锁白天背景
            "unlocked_pipes": [0],  # 默认解锁绿色管道
            "total_games": 0,
            "total_score": 0
        }
        self.data = self.load()

    def load(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "r") as f:
                    return json.load(f)
            except:
                return self.default_data.copy()
        else:
            return self.default_data.copy()

    def save(self):
        with open(self.save_file, "w") as f:
            json.dump(self.data, f, indent=2)

    def update_high_score(self, score):
        if score > self.data["high_score"]:
            self.data["high_score"] = score
            self.save()
            return True
        return False

    def unlock_player(self, player_index):
        if player_index not in self.data["unlocked_players"]:
            self.data["unlocked_players"].append(player_index)
            self.save()

    def unlock_background(self, background_index):
        if background_index not in self.data["unlocked_backgrounds"]:
            self.data["unlocked_backgrounds"].append(background_index)
            self.save()

    def unlock_pipe(self, pipe_index):
        if pipe_index not in self.data["unlocked_pipes"]:
            self.data["unlocked_pipes"].append(pipe_index)
            self.save()

    def check_unlocks(self, score):
        # 根据分数解锁内容
        if score >= 50 and 1 not in self.data["unlocked_players"]:
            self.unlock_player(1)  # 解锁蓝鸟
        if score >= 100 and 1 not in self.data["unlocked_backgrounds"]:
            self.unlock_background(1)  # 解锁夜间模式
        if score >= 200 and 1 not in self.data["unlocked_pipes"]:
            self.unlock_pipe(1)  # 解锁红色管道

    def add_game_statistics(self, score):
        self.data["total_games"] += 1
        self.data["total_score"] += score
        self.save()

    def get_high_score(self):
        return self.data["high_score"]

    def get_unlocked_players(self):
        return self.data["unlocked_players"]

    def get_unlocked_backgrounds(self):
        return self.data["unlocked_backgrounds"]

    def get_unlocked_pipes(self):
        return self.data["unlocked_pipes"]

    def get_total_games(self):
        return self.data["total_games"]

    def get_total_score(self):
        return self.data["total_score"]

    def get_average_score(self):
        if self.data["total_games"] > 0:
            return self.data["total_score"] // self.data["total_games"]
        return 0