import sys,json,time,torch
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
torch.set_num_threads(4)
jobs=json.load(open(sys.argv[1]));out=sys.argv[2]
p=StableDiffusionXLPipeline.from_pretrained("SG161222/RealVisXL_V5.0_Lightning",torch_dtype=torch.float32)
p.scheduler=DPMSolverMultistepScheduler.from_config(p.scheduler.config,use_karras_sigmas=True,algorithm_type="dpmsolver++")
neg="text, watermark, logo, cartoon, illustration, 3d render, deformed hands, extra fingers, blurry, lowres"
import os
for j in jobs:
  f=f"{out}/{j['id']}.jpg"
  if os.path.exists(f):continue
  t=time.time()
  im=p(j['prompt'],negative_prompt=neg,num_inference_steps=j.get("steps",6),guidance_scale=j.get("cfg",1.0),width=768,height=1344,generator=torch.Generator().manual_seed(j.get('seed',7))).images[0]
  im.save(f,quality=92);print(j['id'],round(time.time()-t),flush=True)
