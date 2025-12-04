class Recorder:
    def __init__(self):
        self.frames = []
        self.is_recording = False

    def start_recording(self):
        self.frames = []
        self.is_recording = True

    def stop_recording(self):
        self.is_recording = False

    def record_frame(self, bird_pos, bird_rotation, pipes):
        if self.is_recording:
            # 记录鸟的位置和旋转角度
            frame_data = {
                'bird_x': bird_pos[0],
                'bird_y': bird_pos[1],
                'bird_rotation': bird_rotation,
                'pipes': []
            }

            # 记录所有管道的位置
            for pipe in pipes:
                pipe_data = {
                    'x': pipe.x,
                    'y': pipe.y,
                    'w': pipe.w,
                    'h': pipe.h
                }
                frame_data['pipes'].append(pipe_data)

            self.frames.append(frame_data)

    def get_recording(self):
        return self.frames.copy()