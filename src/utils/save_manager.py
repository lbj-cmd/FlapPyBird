import json
import os

class SaveManager:
    def __init__(self):
        self.save_file = "save_data.json"
        self.default_data = {
            "high_score": 0,
            "unlocked_skins": [0],  # 0: 红鸟
            "unlocked_backgrounds": [0],  # 0: 白天
            "current_skin": 0,
            "current_background": 0
        }
        self.data = self.load_save_data()

    def load_save_data(self):
        """加载本地存档数据"""
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "r") as f:
                    data = json.load(f)
                    # 合并新字段（如果有）
                    for key, value in self.default_data.items():
                        if key not in data:
                            data[key] = value
                    return data
            except (json.JSONDecodeError, IOError):
                return self.default_data
        else:
            return self.default_data

    def save_data(self):
        """保存数据到本地存档"""
        try:
            with open(self.save_file, "w") as f:
                json.dump(self.data, f, indent=4)
        except IOError:
            print("保存数据失败")

    def get_high_score(self):
        return self.data["high_score"]

    def set_high_score(self, score):
        if score > self.data["high_score"]:
            self.data["high_score"] = score
            self.save_data()
            return True  # 新记录
        return False

    def get_unlocked_skins(self):
        return self.data["unlocked_skins"]

    def unlock_skin(self, skin_id):
        if skin_id not in self.data["unlocked_skins"]:
            self.data["unlocked_skins"].append(skin_id)
            self.save_data()

    def get_unlocked_backgrounds(self):
        return self.data["unlocked_backgrounds"]

    def unlock_background(self, bg_id):
        if bg_id not in self.data["unlocked_backgrounds"]:
            self.data["unlocked_backgrounds"].append(bg_id)
            self.save_data()

    def get_current_skin(self):
        return self.data["current_skin"]

    def set_current_skin(self, skin_id):
        if skin_id in self.data["unlocked_skins"]:
            self.data["current_skin"] = skin_id
            self.save_data()

    def get_current_background(self):
        return self.data["current_background"]

    def set_current_background(self, bg_id):
        if bg_id in self.data["unlocked_backgrounds"]:
            self.data["current_background"] = bg_id
            self.save_data()

    def check_unlocks(self, score):
        """根据分数检查并解锁新内容"""
        # 解锁蓝鸟（分数>50）
        if score > 50:
            self.unlock_skin(1)
        # 解锁夜间模式（分数>100）
        if score > 100:
            self.unlock_background(1)
        # 可以添加更多解锁条件
