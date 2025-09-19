import os
import streamlit as st

st.set_page_config(page_title="3D Human Body Explorer", page_icon="🧍", layout="wide")

# ---- Lazy imports to speed startup ----
try:
    import pyvista as pv
    from stpyvista import stpyvista
except Exception as e:
    st.error("❌ Required 3D libraries not found. Please install from requirements.txt")
    st.stop()

# ---- Optional AI explainer (uses OpenAI API if available) ----
OPENAI_ENABLED = False
try:
    import openai
    import os as _os
    if _os.getenv("OPENAI_API_KEY"):
        openai.api_key = _os.getenv("OPENAI_API_KEY")
        OPENAI_ENABLED = True
except Exception:
    OPENAI_ENABLED = False

st.markdown("# 🧍 3D Human Body Explorer")
st.caption("Load skeleton/organs, zoom & rotate, and get AI explanations. Place your 3D models in the `models/` folder (STL/OBJ).")

# ---- Sidebar controls ----
st.sidebar.header("🧩 Model Library")
st.sidebar.write("Put your files in `models/` (e.g., `skeleton.stl`, `heart.stl`, `brain.obj`, `lungs.stl`).")

# Scan models folder
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
available_files = []
for fname in sorted(os.listdir(MODELS_DIR)) if os.path.isdir(MODELS_DIR) else []:
    if fname.lower().endswith((".stl", ".obj", ".ply", ".vtp", ".vtk", ".gltf", ".glb")):
        available_files.append(fname)

if not available_files:
    st.warning("No 3D files found in `models/`. Add STL/OBJ/GLTF etc., then refresh.")
    st.info("Suggested names: `skeleton.stl`, `brain.stl`, `heart.stl`, `lungs.stl`, `kidney_left.stl`, `kidney_right.stl`.")
else:
    st.sidebar.success(f"Found {len(available_files)} model file(s).")

# Preset organ list (maps to filename suggestions); will only load if file exists
presets = {
    "Full Skeleton": "skeleton.stl",
    "Brain": "brain.stl",
    "Heart": "heart.stl",
    "Lungs": "lungs.stl",
    "Liver": "liver.stl",
    "Stomach": "stomach.stl",
    "Left Kidney": "kidney_left.stl",
    "Right Kidney": "kidney_right.stl",
    "Custom File…": None,
}

choice = st.sidebar.selectbox("Choose an organ/model", list(presets.keys()))

custom_file = None
if choice == "Custom File…":
    custom_file = st.sidebar.selectbox("Pick from detected files", available_files) if available_files else None

# Visual options
st.sidebar.header("🎨 Visuals")
bg_dark = st.sidebar.checkbox("Dark background", value=True)
wireframe = st.sidebar.checkbox("Wireframe overlay", value=False)
base_color = st.sidebar.color_picker("Base color", value="#A0AEC0")
opacity = st.sidebar.slider("Opacity", 0.05, 1.0, 1.0, 0.05)
show_axes = st.sidebar.checkbox("Show axes", value=False)

# Scene setup
plotter = pv.Plotter(notebook=False)
plotter.set_background("black" if bg_dark else "white")

# Helper to add mesh safely
def add_mesh_file(path, color="#A0AEC0", opacity=1.0, wire=False):
    try:
        mesh = pv.read(path)
        plotter.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=True, specular=0.3)
        if wire:
            plotter.add_mesh(mesh, style="wireframe", color="#888888", opacity=min(1.0, opacity+0.1), line_width=0.5)
        return True, mesh
    except Exception as e:
        st.error(f"Failed to load `{os.path.basename(path)}`: {e}")
        return False, None

loaded = False
loaded_meshes = []

def try_load(name):
    global loaded
    file_path = os.path.join(MODELS_DIR, name)
    if os.path.exists(file_path):
        ok, mesh = add_mesh_file(file_path, color=base_color, opacity=opacity, wire=wireframe)
        if ok:
            loaded = True
            loaded_meshes.append((name, mesh))

# Load selection
if choice == "Custom File…" and custom_file:
    try_load(custom_file)
else:
    fname = presets[choice]
    if fname:
        try_load(fname)

# Optionally attempt to auto-load any other files as context (e.g., skeleton + organ together)
autoload_context = st.sidebar.checkbox("Auto-load remaining files as context (dimmed)", value=True)
context_opacity = 0.2
if autoload_context and available_files:
    primary = custom_file if (choice == "Custom File…" and custom_file) else presets.get(choice)
    for f in available_files:
        if f != primary:
            add_mesh_file(os.path.join(MODELS_DIR, f), color="#8899AA", opacity=context_opacity, wire=False)

# Camera and axes
plotter.camera_position = "iso"
if show_axes:
    plotter.add_axes(line_width=1, color="white" if bg_dark else "black")

col_view, col_ai = st.columns([2, 1])

with col_view:
    st.subheader("🔍 3D View")
    stpyvista(plotter, key="viewer")

# ---- AI Explainer ----
with col_ai:
    st.subheader("🧠 AI Explainer")
    st.caption("Select an organ above. Get a concise medical explanation.")
    selected_name = custom_file if (choice == "Custom File…" and custom_file) else presets.get(choice) or "unknown"

    # Heuristic organ name from filename
    organ_hint = os.path.splitext(os.path.basename(selected_name))[0].replace("_", " ").title() if selected_name not in (None, "unknown") else "Selected Organ"

    default_facts = {
        "brain": "The brain controls cognition, sensation, and motor function. Major regions include the cerebrum, cerebellum, and brainstem.",
        "heart": "The heart is a muscular pump with four chambers that maintains systemic and pulmonary circulation.",
        "lungs": "The lungs perform gas exchange. Alveoli increase surface area for efficient oxygen uptake and CO₂ removal.",
        "liver": "The liver detoxifies blood, synthesizes proteins, and produces bile for fat digestion.",
        "stomach": "The stomach initiates protein digestion with acid and enzymes, churning food into chyme.",
        "kidney left": "The kidneys filter blood to form urine, regulate electrolytes, and maintain acid-base balance.",
        "kidney right": "The kidneys filter blood to form urine, regulate electrolytes, and maintain acid-base balance.",
        "skeleton": "The skeleton provides structural support, protects organs, and facilitates movement with muscles.",
    }

    # Pick a default based on organ_hint
    key = organ_hint.lower()
    fact = None
    for k,v in default_facts.items():
        if k in key:
            fact = v
            break
    if fact is None:
        fact = "This organ is part of the human body and plays a role in maintaining homeostasis and function."

    st.write(f"**Selected:** `{organ_hint}`")
    st.info(fact)

    # Optional AI generation
    if OPENAI_ENABLED:
        with st.expander("Generate detailed explanation with AI", expanded=False):
            level = st.selectbox("Detail level", ["Concise (100 words)", "Standard (200 words)", "Detailed (400 words)"])
            focus = st.text_input("Focus (e.g., anatomy, physiology, common diseases, imaging landmarks)", value="anatomy and function")
            btn = st.button("Generate with AI")
            if btn:
                target_words = {"Concise (100 words)": 100, "Standard (200 words)": 200, "Detailed (400 words)": 400}[level]
                prompt = (
                    f"Explain the human {organ_hint} with focus on {focus}. "
                    f"Audience: medical student. "
                    f"Length: ~{target_words} words. "
                    "Use factual, neutral tone and avoid clinical advice."
                )
                try:
                    resp = openai.ChatCompletion.create(
                        model="gpt-4o-mini",
                        messages=[{"role":"user","content":prompt}],
                        temperature=0.5,
                    )
                    st.write(resp.choices[0].message["content"])
                except Exception as e:
                    st.error(f"AI generation failed: {e}")
    else:
        st.caption("Tip: Set the environment variable `OPENAI_API_KEY` to enable AI explanations.")

# Footer
st.markdown("---")
st.caption("Controls: Use mouse to rotate (LMB), pan (RMB), and zoom (scroll). Add more files into `models/` and refresh.")
