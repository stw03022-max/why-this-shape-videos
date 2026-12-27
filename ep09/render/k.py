"""사진 같은 그림. i(밑그림)가 있으면 그 위에, 없으면 새로. 세 단계로 나눠 메모리를 아낀다. python k.py 목록.json"""
import sys,time,json,torch,os,gc,numpy as np
sys.path.insert(0,"/tmp/claude-0/s/884718978746/scratchpad/wt/lib")
from PIL import Image
from diffusers import StableDiffusionXLPipeline as P,StableDiffusionXLImg2ImgPipeline as Q,EulerDiscreteScheduler as E,UNet2DConditionModel as U,AutoencoderKL as A
from diffusers.image_processor import VaeImageProcessor as VP
M="m";O="o";F=torch.float32;J=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(f"{O}/{j['n']}.png")];torch.set_num_threads(4);torch.set_grad_enabled(False)
p=P.from_pretrained(M,unet=None,vae=None,torch_dtype=F);T={j["n"]:p.encode_prompt(j["p"],do_classifier_free_guidance=False) for j in J};del p;gc.collect()
v=A.from_pretrained(M,subfolder="vae",torch_dtype=F);v.enable_tiling();sf=v.config.scaling_factor
for j in J:
    if "i" in j: j["lat"]=v.encode(VP().preprocess(Image.open(j["i"]).convert("RGB"))).latent_dist.mean*sf
gc.collect();u=U.from_pretrained(M,subfolder="unet",torch_dtype=F,low_cpu_mem_usage=True)
a=P.from_pretrained(M,text_encoder=None,text_encoder_2=None,unet=u,vae=v);a.scheduler=E.from_config(a.scheduler.config,timestep_spacing="trailing");b=Q(**{k:x for k,x in a.components.items() if k not in("image_encoder","feature_extractor")});L={}
for j in J:
    t=time.time();e=T[j["n"]];k=dict(prompt_embeds=e[0],pooled_prompt_embeds=e[2],guidance_scale=1.0,output_type="latent",generator=torch.Generator().manual_seed(j.get("s",7)))
    L[j["n"]]=(b(image=j["lat"],strength=j["f"],num_inference_steps=j.get("k",8),**k) if "i" in j else a(width=j.get("w",640),height=j.get("h",1152),num_inference_steps=j.get("k",5),**k)).images;torch.save(L[j["n"]],f"{O}/{j['n']}.pt");print(j["n"],round(time.time()-t),"s",flush=True);gc.collect()
del a,b,u;gc.collect()
for n,l in L.items(): VP().postprocess(v.decode(l/sf).sample)[0].save(f"{O}/{n}.png");os.remove(f"{O}/{n}.pt")
print("끝",flush=True)
