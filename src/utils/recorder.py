from typing import List, Dict, Tuple


class Recorder:
    def __init__(self):
        self.recorded_frames: List[Dict] = []
        self.is_recording = False

    def start_recording(self):
        """开始记录游戏数据"""
        self.recorded_frames.clear()
        self.is_recording = True

    def stop_recording(self):
        """停止记录游戏数据"""
        self.is_recording = False

    def record_frame(self, player_x: float, player_y: float, player_rot: float, 
                    upper_pipes: List[Tuple[float, float]], lower_pipes: List[Tuple[float, float]],
                    score: int):
        """记录一帧的游戏状态"""
        if not self.is_recording:
            return
        
        frame_data = {
            'player_x': player_x,
            'player_y': player_y,
            'player_rot': player_rot,
            'upper_pipes': upper_pipes.copy(),
            'lower_pipes': lower_pipes.copy(),
            'score': score
        }
        self.recorded_frames.append(frame_data)

    def get_recorded_data(self) -> List[Dict]:
        """获取所有记录的帧数据"""
        return self.recorded_frames.copy()

    def clear(self):
        """清除所有记录的数据"""
        self.recorded_frames.clear()
        self.is_recording = False
