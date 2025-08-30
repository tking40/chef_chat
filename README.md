# Chef Chat 🍳

A voice-controlled cooking assistant that lets you talk to your recipes! Ask questions about ingredients, cooking steps, substitutions, and timing while you cook hands-free.

## Quick Start

### 1. Install Dependencies

```bash
uv sync
```

### 2. Set up Environment

Create a `.env` file with your API key:

```bash
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
```

### 3. Run with a Recipe

```bash
uv run python main.py recipe.txt
```

### 4. Start Cooking!

- Press Enter to start recording (5 seconds by default)
- Ask your question: *"What's the next step?"* or *"How long should I cook this?"*
- Get voice responses with cooking guidance
- Say *"exit"* to quit

## Usage Examples

### Basic Usage
```bash
# Use the included sample recipe
uv run python main.py recipe.txt

# Use a recipe from a URL
uv run python main.py "https://example.com/recipe"

# Customize recording duration
uv run python main.py recipe.txt --duration 3

# Use different models
uv run python main.py recipe.txt --whisper-model small --llm-model gpt-4
```

## Configuration

### Environment Variables
- `OPENAI_API_KEY` - Required for LLM responses (GPT models)
- For Claude models, you'll need appropriate API keys configured in LiteLLM

### Audio Setup
- **macOS**: Uses `afplay` for audio playback (built-in)
- **Linux/Windows**: May need additional audio packages
- **Microphone**: Ensure your microphone is properly configured

## Architecture
- OpenAI Whisper for speech recognition
- LiteLLM for unified AI model access
- Google Text-to-Speech for voice output

```
Mic → Record → Whisper → LLM → TTS → Speaker
```
