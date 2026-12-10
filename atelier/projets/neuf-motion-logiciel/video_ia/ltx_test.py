# Job envoyé au serveur Blender Colab : lance un test LTX-Video (image de début -> image de fin) avec le Python système.
import os, subprocess, sys, textwrap
OUT = os.environ["COLAB3D_OUT"]; WORK = os.environ["COLAB3D_WORK"]
def sh(c):
    print(">>", c, flush=True); r = subprocess.run(c, shell=True, capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-3000:], flush=True); return r.returncode
sh("nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv")
sh("/usr/bin/python3 -m pip install -q -U diffusers 'transformers<5' protobuf accelerate sentencepiece imageio imageio-ffmpeg")
code = textwrap.dedent(r'''
import torch, time, os
from PIL import Image
from diffusers import LTXConditionPipeline
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video
W,H,N = 480,640,41
work=os.environ["COLAB3D_WORK"]; out=os.environ["COLAB3D_OUT"]
a=Image.open(work+"/cles/k08.png").convert("RGB").resize((W,H),Image.LANCZOS)
b=Image.open(work+"/cles/k10.png").convert("RGB").resize((W,H),Image.LANCZOS)
t=time.time()
import gc
from transformers import T5EncoderModel
R="Lightricks/LTX-Video-0.9.5"
prompt=("A young Black woman in a yellow oversized blazer and gold hoop earrings holds a yellow Coca-Cola Zero Limon can in front of a seamless yellow studio wall. "
        "She slowly lifts her head, opens her eyes and breaks into a wide natural smile, looking into the camera, subtle breathing, gentle head motion. "
        "Static camera, warm golden studio light, photorealistic commercial footage, sharp focus.")
neg="worst quality, blurry, distorted face, deformed hands, extra fingers, jittery, morphing, text, watermark"
# Étape 1 : encodeur de texte seul, chargé directement sur le GPU (évite de saturer la RAM)
te=T5EncoderModel.from_pretrained(R,subfolder="text_encoder",torch_dtype=torch.float16,device_map="cuda",low_cpu_mem_usage=True)
tp=LTXConditionPipeline.from_pretrained(R,text_encoder=te,transformer=None,vae=None,torch_dtype=torch.float16)
with torch.no_grad():
    pe,pm,ne,nm=tp.encode_prompt(prompt_embeds=pe,prompt_attention_mask=pm,negative_prompt_embeds=ne,negative_prompt_attention_mask=nm,do_classifier_free_guidance=True,device="cuda")
del tp,te; gc.collect(); torch.cuda.empty_cache()
print("texte encodé", time.time()-t, flush=True)
# Étape 2 : transformer + VAE sur le GPU
pipe=LTXConditionPipeline.from_pretrained(R,text_encoder=None,tokenizer=None,torch_dtype=torch.float16,low_cpu_mem_usage=True)
pipe.to("cuda"); pipe.vae.enable_tiling()
print("chargé", time.time()-t, flush=True)
g=torch.Generator("cuda").manual_seed(7)
v=pipe(conditions=[LTXVideoCondition(image=a,frame_index=0),LTXVideoCondition(image=b,frame_index=N-1)],
       prompt_embeds=pe,prompt_attention_mask=pm,negative_prompt_embeds=ne,negative_prompt_attention_mask=nm,width=W,height=H,num_frames=N,num_inference_steps=30,guidance_scale=3.0,generator=g).frames[0]
export_to_video(v,out+"/ltx_k08_k10.mp4",fps=24)
print("fini", time.time()-t, flush=True)
''')
open(WORK + "/ltx_run.py", "w").write(code)
rc = sh(f"cd {WORK} && COLAB3D_WORK={WORK} COLAB3D_OUT={OUT} /usr/bin/python3 ltx_run.py")
sys.exit(1 if rc else 0)
