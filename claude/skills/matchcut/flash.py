# WCAG 2.3.1: no more than three general flashes (pairs of opposing changes of 10% relative luminance, darker side under .8) in any second, over a quarter of the frame
import subprocess,sys,numpy as np
w,h=96,54
n,d=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0",sys.argv[1]],capture_output=True,text=True).stdout.strip().split("/"); fps=int(n)/int(d)
b=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
v=np.frombuffer(b,np.uint8).reshape(-1,h,w,3)/255; l=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722])
ev=[]
for i in range(1,len(l)):
    d=l[i]-l[i-1]; lo=np.minimum(l[i],l[i-1])<.8
    for s in (1,-1):
        a=((d*s>=.1)&lo).mean()
        if a>=.10: ev.append((i/fps,s,round(a,2)))
worst=(0,0)
for lim in (.25,.10):
    e=[x for x in ev if x[2]>=lim]; worst=(0,0)
    for i,(t,_,_) in enumerate(e):
        seq=[s for T,s,_ in e if t<=T<t+1]; alt=sum(1 for a,b in zip(seq,seq[1:]) if a!=b)+1; worst=max(worst,(alt/2,round(t,2)))
    print("area over",lim,"-> worst flashes in one second, at:",worst)
