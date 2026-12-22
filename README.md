# Blockbuster AI — Roblox-style Story Video Generator

A beginner-friendly starter project that turns a JSON story script into a vertical, block-character animated MP4. It runs locally and does not require a paid AI API.

## What this starter version does
- Makes a 720 × 1280 (9:16) video at 24 FPS.
- Draws two original block-style hunter characters.
- Creates simple animated scene backgrounds, title cards, location labels and dialogue captions.
- Exports an MP4 to the `output/` folder.

This is a procedural 2D animation prototype. It does **not** generate cinematic 3D Roblox footage, AI voices, or original AI artwork yet. The characters are original placeholders, not Roblox assets or characters from a TV series.

## Requirements
- Python 3.10 or newer
- Internet connection for the first-time Python package installation
- FFmpeg is provided through `imageio-ffmpeg` for MP4 encoding

## Run it on Windows
1. Install Python from https://www.python.org/downloads/ . During setup, tick **Add Python to PATH**.
2. Download or clone this repository.
3. Open the project folder in VS Code.
4. Open Terminal → New Terminal.
5. Install the packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Generate the sample video:

   ```bash
   python main.py
   ```

7. Find your video at `output/roblox_story.mp4`.

## Run with your own script

Edit `scripts/sample_story.json`. Keep the same structure:

```json
{
  "title": "YOUR STORY TITLE",
  "scenes": [
    {
      "duration": 6,
      "location": "Abandoned town",
      "background": "night",
      "action": "walking",
      "narration": "Describe what happens in this scene.",
      "dialogue": "ALEX: We should get out of here."
    }
  ]
}
```

Supported backgrounds: `night`, `forest`, `road`, `motel`, `day`.
Supported actions: `standing`, `walking`, `running`.

Then run:

```bash
python main.py --script scripts/sample_story.json --output output/my_episode.mp4
```

## Upload to GitHub
1. Sign in at https://github.com/.
2. Click **New repository**.
3. Name it `blockbuster-ai`.
4. Choose **Public** if you want others to see and contribute.
5. Create the repository.
6. In the repository page, choose **Add file → Upload files**.
7. Upload `main.py`, `requirements.txt`, `README.md`, `.gitignore`, and the `scripts` folder.
8. Click **Commit changes**.

Do not upload generated videos unless you intentionally want them in the repository; video files can be large.

## Roadmap
- [ ] More character customization
- [ ] Real scene layouts and camera movement
- [ ] Optional voice narration
- [ ] Sound effects and music with licensed audio
- [ ] 3D scene generation/rendering
- [ ] Script-writing assistant integration

## Contributing
Issues and pull requests are welcome. Be clear about bugs, improvements, and tested changes.
