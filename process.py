import os
import subprocess
import whisper
from pathlib import Path

class AudioToSubtitle:
    def __init__(self, model_size="medium"):
        """初始化，加载Whisper模型，model_size可选tiny、base、small、medium、large"""
        self.model = whisper.load_model(model_size)
        print(f"已加载 {model_size} 模型，开始处理...")

    def extract_audio_from_video(self, video_path, audio_output="temp_audio.wav"):
        """从视频中提取音频"""
        if not os.path.exists(video_path):
            print(f"错误：视频文件 {video_path} 不存在")
            return None
        # 使用ffmpeg提取音频
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-y",  # 覆盖现有文件
            "-vn",  # 不处理视频流
            "-acodec", "pcm_s16le",  # 音频编码
            "-ar", "16000",  # 采样率
            "-ac", "1",  # 单声道
            audio_output
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            print("提取音频失败")
            print("错误信息:", result.stderr)
            return None
        return audio_output

    def transcribe_audio(self, audio_path, language=None):
        """转录音频为文字，返回带时间戳的片段"""
        if not os.path.exists(audio_path):
            print(f"错误：音频文件 {audio_path} 不存在")
            return None
        # 转录音频
        result = self.model.transcribe(audio_path, language=language, verbose=True)
        return result["segments"]

    def generate_subtitle_file(self, segments, output_file="subtitle.srt"):
        """生成SRT格式的字幕文件"""
        with open(output_file, "w", encoding="utf-8") as f:
            for i, segment in enumerate(segments, 1):
                # 转换时间格式
                start = self._format_time(segment["start"])
                end = self._format_time(segment["end"])
                f.write(f"{i}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{segment['text'].strip()}\n\n")
        print(f"字幕已生成至: {output_file}")
        return output_file

    def _format_time(self, seconds):
        """将秒数转换为SRT格式的时间（hh:mm:ss,mmm）"""
        hours = int(seconds // 3600)
        seconds %= 3600
        minutes = int(seconds // 60)
        seconds = seconds % 60
        milliseconds = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{int(seconds):02d},{milliseconds:03d}"

    def process_video(self, video_path, output_dir="subtitles", language=None):
        """处理视频，提取音频并生成字幕"""
        os.makedirs(output_dir, exist_ok=True)
        video_name = Path(video_path).stem
        audio_path = os.path.join(output_dir, f"{video_name}_temp.wav")
        subtitle_path = os.path.join(output_dir, f"{video_name}.srt")

        # 提取音频
        audio_path = self.extract_audio_from_video(video_path, audio_path)
        if not audio_path:
            return None

        # 转录音频
        segments = self.transcribe_audio(audio_path, language)
        if not segments:
            return None

        # 生成字幕文件
        self.generate_subtitle_file(segments, subtitle_path)

        # 删除临时音频文件
        os.remove(audio_path)
        return subtitle_path

if __name__ == "__main__":
    # 示例用法
    video_path = "E:/learningInDurham/activity/theBubble/intro.mp4"  # 替换为你的视频路径
    processor = AudioToSubtitle(model_size="medium")  # 可根据需求选择模型大小
    processor.process_video(video_path, language="en")  # language设为"zh"可识别中文，默认自动检测