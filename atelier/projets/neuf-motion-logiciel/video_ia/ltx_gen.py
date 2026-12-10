# Job Colab : génère les plans LTX-Video décrits dans WORK/spec.json (modèle chargé une seule fois).
# Lancé par Blender (serveur colab3d) ; le vrai travail tourne dans le Python système de Colab.
import os, subprocess, sys, textwrap
OUT = os.environ["COLAB3D_OUT"]; WORK = os.environ["COLAB3D_WORK"]
def sh(c):
    print(">>", c[:200], flush=True)
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print(r.stdout[-6000:], r.stderr[-6000:], flush=True)
    return r.returncode
sh("nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv; free -g | head -2")
sh("/usr/bin/python3 -m pip install -q -U diffusers 'transformers<5' protobuf accelerate sentencepiece imageio imageio-ffmpeg")
code = textwrap.dedent(r'''
import torch, time, os, json, gc
import numpy as np, imageio
from PIL import Image
from diffusers import LTXConditionPipeline
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from transformers import T5EncoderModel
R = "Lightricks/LTX-Video-0.9.5"
work = os.environ["COLAB3D_WORK"]; out = os.environ["COLAB3D_OUT"]
spec = json.load(open(work + "/spec.json"))
t0 = time.time()

def load_img(p, W, H):
    return Image.open(os.path.join(work, p)).convert("RGB").resize((W, H), Image.LANCZOS)
def load_vid(p, a, b, W, H):
    r = imageio.get_reader(os.path.join(work, p)); fr = []
    for i, f in enumerate(r):
        if a <= i <= b: fr.append(Image.fromarray(f).convert("RGB").resize((W, H), Image.LANCZOS))
    r.close(); return fr

# 1) encodeur de texte seul sur le GPU : encode tous les prompts, puis libéré (la RAM Colab est petite)
te = T5EncoderModel.from_pretrained(R, subfolder="text_encoder", torch_dtype=torch.float16, device_map="cuda", low_cpu_mem_usage=True)
tp = LTXConditionPipeline.from_pretrained(R, text_encoder=te, transformer=None, vae=None, torch_dtype=torch.float16)
emb = {}
with torch.no_grad():
    for j in spec["jobs"]:
        emb[j["name"]] = [x.cpu() for x in tp.encode_prompt(prompt=j["prompt"], negative_prompt=spec["negative"],
                                                           do_classifier_free_guidance=True, device="cuda")]
del tp, te; gc.collect(); torch.cuda.empty_cache()
print("prompts encodés", round(time.time() - t0), "s", flush=True)

# 2) transformer + VAE sur le GPU
pipe = LTXConditionPipeline.from_pretrained(R, text_encoder=None, tokenizer=None, torch_dtype=torch.float16, low_cpu_mem_usage=True)
pipe.to("cuda"); pipe.vae.enable_tiling()
print("modèle chargé", round(time.time() - t0), "s", flush=True)

for j in spec["jobs"]:
    W, H, N = j["w"], j["h"], j["frames"]
    conds = []
    for c in j["conditions"]:
        if "image" in c:
            conds.append(LTXVideoCondition(image=load_img(c["image"], W, H), frame_index=c["frame"], strength=c.get("strength", 1.0)))
        else:
            conds.append(LTXVideoCondition(video=load_vid(c["video"], c["from"], c["to"], W, H), frame_index=c["frame"], strength=c.get("strength", 1.0)))
    pe, pm, ne, nm = [x.to("cuda") for x in emb[j["name"]]]
    for seed in j.get("seeds", [0]):
        t1 = time.time()
        g = torch.Generator("cuda").manual_seed(seed)
        v = pipe(conditions=conds, prompt_embeds=pe, prompt_attention_mask=pm, negative_prompt_embeds=ne,
                 negative_prompt_attention_mask=nm, width=W, height=H, num_frames=N, frame_rate=j.get("fps", 24),
                 num_inference_steps=j.get("steps", 40), guidance_scale=j.get("guidance", 3.0),
                 decode_timestep=j.get("decode_timestep", 0.05), decode_noise_scale=j.get("decode_noise_scale", 0.025),
                 image_cond_noise_scale=j.get("image_cond_noise_scale", 0.15),
                 generator=g, output_type="np").frames[0]
        v = (np.clip(v, 0, 1) * 255).round().astype(np.uint8)
        name = f'{j["name"]}_s{seed}.mp4'
        w = imageio.get_writer(os.path.join(out, name), fps=j.get("fps", 24), codec="libx264",
                               ffmpeg_params=["-crf", "10", "-preset", "slow"], pixelformat="yuv444p", macro_block_size=1)
        for f in v: w.append_data(f)
        w.close()
        # copie dans WORK pour pouvoir enchaîner le plan suivant (conditionnement vidéo)
        w = imageio.get_writer(os.path.join(work, name), fps=j.get("fps", 24), codec="libx264",
                               ffmpeg_params=["-crf", "10"], pixelformat="yuv444p", macro_block_size=1)
        for f in v: w.append_data(f)
        w.close()
        print("fini", name, v.shape, round(time.time() - t1), "s", flush=True)
        gc.collect(); torch.cuda.empty_cache()
print("total", round(time.time() - t0), "s", flush=True)
''')
open(WORK + "/ltx_gen_run.py", "w").write(code)
print(">> génération (progression en direct dans log.txt)", flush=True)
rc = subprocess.run(f"cd {WORK} && COLAB3D_WORK={WORK} COLAB3D_OUT={OUT} /usr/bin/python3 -u ltx_gen_run.py", shell=True).returncode
sys.exit(1 if rc else 0)
