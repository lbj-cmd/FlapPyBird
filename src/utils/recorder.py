from dataclasses import dataclass, field
from typing import List


@dataclass
class FrameData:
    player_x: float
    player_y: float
    player_rot: float
    pipes: List[dict] = field(default_factory=list)


class Recorder:
    def __init__(self):
        self.frames: List[FrameData] = []
        self.is_recording: bool = False

    def start_recording(self):
        self.frames = []
        self.is_recording = True

    def stop_recording(self):
        self.is_recording = False

    def record_frame(self, player, pipes):
        if not self.is_recording:
            return

        # 记录玩家状态
        player_data = {
            'x': player.x,
            'y': player.y,
            'rot': player.rot
        }

        # 记录管道状态
        pipe_data = []
        for up_pipe, low_pipe in zip(pipes.upper, pipes.lower):
            pipe_data.append({
                'upper_x': up_pipe.x,
                'upper_y': up_pipe.y,
                'lower_x': low_pipe.x,
                'lower_y': low_pipe.y
            })

        # 添加到帧数据
        frame = FrameData(
            player_x=player_data['x'],
            player_y=player_data['y'],
            player_rot=player_data['rot'],
            pipes=pipe_data
        )
        self.frames.append(frame)

    def get_frames(self) -> List[FrameData]:
        return self.frames.copy()

    def has_data(self) -> bool:
        return len(self.frames) > 0
