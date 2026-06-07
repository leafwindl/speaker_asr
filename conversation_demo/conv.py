import logging
import time

import pyaudio
from audio.audio import Audio


##直接调用audio应该也是一样的。current_idx只有克隆才需要，而且每一句话都需要，所以时间会变长
# --- 配置常量 ---
CONFIG = {
    # # 阿里千问兼容模式 Endpoint
    # 'BASE_URL': "https://dashscope.aliyuncs.com/compatible-mode/v1",
    # 'API_KEY': os.getenv("DASHSCOPE_API_KEY"),
    # 'MODEL_NAME': "qwen-plus",
    # 'SYSTEM_PROMPT': "你是一个专业的AI教师助手，回答简洁明了口语化，不使用emoji等，只使用文字和基础的标点符号如。，！？，每次回答在20至100字以内。",
    # 'HISTORY_LIMIT': 20,
    # 'SAVE_DIR': "conversations_log",

    # [新增] 流式输出开关
    # True:  流式输出 (逐字蹦出，延迟低，适合TTS)
    # False: 一次性输出 (等待全部生成完才显示)
    'STREAM_OUTPUT':False
}

# 从麦克风获取实时音频流生成器（测试方法）
VAD_CHUNK_SIZE = 3200  # 200ms of 16kHz audio (16000 samples/sec * 0.2 sec)
def microphone_audio_stream_generator(chunk_size=VAD_CHUNK_SIZE, duration_seconds=10):
    """
    从麦克风获取实时音频流
    Args:
        chunk_size: 每次读取的字节数
        duration_seconds: 录音持续时间（秒），None表示无限
    """
    p = pyaudio.PyAudio()
    
    # 配置音频参数（与您的main.py配置一致）
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000  # 16kHz采样率
    
    stream = p.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        frames_per_buffer=chunk_size
    )
    
    print("🎤 开始录音，请说话...")
    print("按 Ctrl+C 停止录音")
    
    try:
        start_time = time.time()
        while duration_seconds is None or (time.time() - start_time) < duration_seconds:
            audio_data = stream.read(chunk_size, exception_on_overflow=False)
            yield audio_data
            
    except KeyboardInterrupt:
        print("\n⏹️  用户停止录音")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()
        print("🎧 麦克风已关闭")

# --- 设置日志 ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- 音频推送程序 ---

# # --- 接口层 ---

class ChatInterface:
    def __init__(self):
        pass
        self.audio = Audio()
    # ... existing code ...
    def get_user_input(self) -> str:
        """
        获取用户输入（修复 stream2text 返回字符串问题）
        """
        try:
            mode_str = "流式" if CONFIG['STREAM_OUTPUT'] else "一次性"
            print(f"\n[{mode_str}模式] 按下回车键开始语音识别...")
            input()  # 等待用户按回车，模拟点击按钮
            
            # 调用语音识别（返回的是字符串）
            
            #机器人输入
            # recognized_text = self.audio.stream2text("239.168.123.161:5555", duration=7)

            #本地麦克风输入测试
            recognized_text = self.audio.audio_processor.process_audio_stream(microphone_audio_stream_generator(duration_seconds=7))
            recognized_text = str('\n'.join([f"{res['speaker']}: {res['text']}" for res in recognized_text if 'text' in res]))


            # === 修复：直接处理字符串结果 ===
            print("\n=== 识别结果 ===")
            
            user_input = recognized_text
            
            print(f"自动输入: '{user_input}'")
            return user_input

        except Exception as e:
            print(f"[ERROR] 语音识别异常: {str(e)}")
            return ""
# ... existing code ...

def main():
    print(f"=== 语音对话系统 (VoxCPM 流式版) ===")
    
    handle = ChatInterface()
    while True:
        user_text = handle.get_user_input()
        
        if not user_text:
            continue

        # # 生成本次回答的唯一ID (用于存放音频片段)
        # timestamp = str(int(time.time()))
        
        # # 获取 LLM 响应流
        # response_gen = engine.chat(user_text)
        
        # # 处理输出并播放语音
        # handle.handle_ai_output_with_voice(response_gen, timestamp, stream_mode=CONFIG['STREAM_OUTPUT'])

if __name__ == "__main__":
    main()