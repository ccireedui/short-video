# Zero-Cost Automated Content Pipeline

A modular, local-first python application that autonomously generates short-form video content.

## Setup

1.  Install Python 3.10+
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    playwright install
    ```
3.  Set up environment variables in `.env`:
    ```
    PEXELS_API_KEY=your_key_here
    GEMINI_API_KEY=your_key_here
    # or
    OPENAI_API_KEY=your_key_here
    ```

## Usage

```bash
python main.py
```
