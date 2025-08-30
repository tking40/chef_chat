import argparse
import os
import sounddevice as sd
from scipy.io.wavfile import write
import whisper
from litellm import completion
import warnings

from dotenv import load_dotenv
import requests  # Add this import at the top
from bs4 import BeautifulSoup  # Add this import at the top
from gtts import gTTS

load_dotenv()

# Suppress the FP16 warning from Whisper
warnings.filterwarnings("ignore", message="FP16 is not supported on CPU; using FP32 instead")

def read_recipe(file_path):
    """Read and return the content of the recipe file or fetch from URL"""
    if file_path.startswith("http://") or file_path.startswith("https://"):
        response = requests.get(file_path)
        response.raise_for_status()  # Raise an error for bad responses
        
        # Use BeautifulSoup to parse the HTML and extract text
        soup = BeautifulSoup(response.content, 'html.parser')
        # Extract the main content (you may need to adjust the selector based on the webpage structure)
        recipe_text = soup.get_text(separator='\n', strip=True)
        return recipe_text
    else:
        with open(file_path, 'r') as file:
            return file.read()

def record_audio(duration=5, fs=44100):
    """Record audio from microphone for given duration"""
    print("Listening...")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    write("input.wav", fs, recording)
    return "input.wav"

def transcribe_audio(file_path, model):
    """Transcribe audio to text using Whisper"""
    result = model.transcribe(file_path)
    return result["text"]

def ask_llm(recipe, question, message_history, llm_model="gpt-4o-mini"):
    """Query LiteLLM with the recipe context and maintain message history"""
    # Set up system prompt
    system_prompt = f"""
    You are a helpful cooking assistant. The user is working with the following recipe:
    {recipe}
    Respond very concisely and helpfully to their questions about ingredients, steps, substitutions, or cooking times. Do NOT provide more than 1 step at a time unless asked to. Keep responses minimal.
    """
    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ] + message_history + [{"role": "user", "content": question}]

    response = completion(
        model=llm_model,
        messages=messages,
        api_key=os.getenv("OPENAI_API_KEY")
    )

    return response.choices[0].message['content']
def speak(text, speed=1.5):
    """Convert text to speech using gTTS for more natural sound
    
    Args:
        text (str): Text to convert to speech
        speed (float): Playback speed multiplier (0.5 = half speed, 2.0 = double speed)
    """
    tts = gTTS(text=text, lang='en')
    tts.save("response.mp3")
    # Use 'afplay' on macOS with speed control
    os.system(f"afplay -r {speed} response.mp3")

def main():
    parser = argparse.ArgumentParser(description="Recipe Voice Assistant")
    parser.add_argument("recipe_file", help="Path to recipe text file")
    parser.add_argument("--duration", type=int, default=3,
                       help="Recording duration in seconds")
    parser.add_argument("--whisper-model", default="base",
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper model size")
    parser.add_argument("--llm-model", default="gpt-5-nano-2025-08-07",
                       choices=["gpt-4o-mini", "gpt-4", "gpt-3.5-turbo", "gpt-5-nano-2025-08-07", "claude-3-sonnet-20240229"],
                       help="LLM model to use for responses")
    parser.add_argument("--history-length", type=int, default=6,
                       help="Number of messages to keep in history")
    args = parser.parse_args()

    # Read recipe file
    recipe = read_recipe(args.recipe_file)
    print("Recipe loaded successfully!")

    # Load Whisper model once for reuse
    print(f"Loading Whisper model ({args.whisper_model})...")
    whisper_model = whisper.load_model(args.whisper_model)
    print("Whisper model loaded successfully!")

    message_history = []  # Initialize message history
    
    try:
        while True:
            input("Press Enter to start listening...")  # Wait for key press
            # Record and transcribe audio
            audio_file = record_audio(duration=args.duration)
            question = transcribe_audio(audio_file, whisper_model)
            
            if "exit" in question.lower():
                print("Goodbye!")
                break
                
            print(f"Question: {question}")
            
            # Get LLM response
            response = ask_llm(recipe, question, message_history, args.llm_model)
            print(f"Answer: {response}")
            
            # Speak the response
            speak(response)
            
            # Update message history with length limit
            message_history.append({"role": "user", "content": question})
            message_history.append({"role": "assistant", "content": response})
            if len(message_history) > args.history_length * 2:  # Multiply by 2 since each QA adds 2 messages
                message_history = message_history[-args.history_length * 2:]
            
    except KeyboardInterrupt:
        print("\nExiting...")

if __name__ == "__main__":
    main()