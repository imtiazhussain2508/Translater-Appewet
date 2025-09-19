# 3D Human Body Explorer (Streamlit)

This app lets you load 3D human anatomy models (skeleton/organs) and explore them interactively in the browser.
It also includes an optional AI explainer (uses OpenAI API if `OPENAI_API_KEY` is set).

## Folder Structure
```
med3d_app/
  app.py
  requirements.txt
  models/           # put your `.stl`, `.obj`, `.gltf`, `.glb` here
```
Suggested filenames:
- `skeleton.stl`
- `brain.stl`
- `heart.stl`
- `lungs.stl`
- `liver.stl`
- `stomach.stl`
- `kidney_left.stl`
- `kidney_right.stl`

## Install
```bash
pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```

## Enable AI
Set your API key as an environment variable before running:
```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="sk-..."
# macOS/Linux
export OPENAI_API_KEY="sk-..."
```

Then click **Generate detailed explanation with AI** in the app.
