"""Render one offline MP4 from the paper's sort example and measured choices."""
import argparse
from array import array
import json
import math
from pathlib import Path
import subprocess
import tempfile
import wave

from PIL import Image, ImageChops, ImageStat

from .story import HERE, script
from .frames import render, SIZE, TIME
from ..record import check

FPS = 30
SAMPLES = 48000
FF = ["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-threads","2"]


def bell(track,frame,frequency,strength,seconds=.91):
    start = round(frame*SAMPLES/FPS)
    n = round(seconds*SAMPLES)
    check(start+n<=len(track),"ring length")
    for i in range(n):
        t = i/SAMPLES
        a = min(t/.015,1)*math.exp(-4*i/n)*min(1,(n-i)/(.1*SAMPLES))
        w = math.tau*t*frequency
        s = strength*a*(math.sin(w)+.18*math.sin(2*w)+.04*math.sin(4*w))
        track[start+i] += round(s*32768)


def tones(path):
    track = array("h",[0])*(TIME[-1]*SAMPLES//FPS)
    c,d,e,g,a = 261.626,293.665,329.628,391.995,440.
    # The input and output phrases encode two eights versus one.
    for start,notes,space in [(0,[g,c,g],5),(22,[c,g],4),
                              (168,[e,g],9),(365,[d,c],6),(436,[g/2],1),
                              (567,[d,e],5),(597,[g],1),(755,[e,c],6),
                              (994,[d,g],4),(1047,[g,d],4),(1191,[c,e,g],8),
                              (1262,[a,g],8)]:
        for i,freq in enumerate(notes):
            bell(track,start+space*i,freq,.116 if i==0 else .09)
    for freq in (c/2,e,g):
        bell(track,1288,freq,.06,1.82)
    check(max(map(abs,track))<16384,"audio headroom")
    with wave.open(str(path),"wb") as fp:
        fp.setparams((1,2,SAMPLES,0,"NONE",""))
        if __import__("sys").byteorder!="little":
            track.byteswap()
        fp.writeframes(track.tobytes())


def encode(dest,low):
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        sound = Path(tmp)/"music.wav"
        movie = Path(tmp)/"movie.mp4"
        tones(sound)
        command = FF+["-f","rawvideo","-pixel_format","rgb24","-video_size","1920x1080",
                      "-framerate",str(FPS),"-i","pipe:0","-i",str(sound),
                      "-map","0:v:0","-map","1:a:0","-map_metadata","-1",
                      "-vf","scale=out_color_matrix=bt709:flags=bicubic+accurate_rnd",
                      "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
                      "-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
                      "-g","90","-preset","veryfast","-threads","2",
                      "-c:a","aac","-b:a","128k","-movflags","+faststart",str(movie)]
        prev = None
        with subprocess.Popen(command,stdin=subprocess.PIPE) as p:
            for t in range(TIME[-1]):
                img = render(t,low)
                if img is not prev:
                    raw = img.tobytes()
                    prev = img
                p.stdin.write(raw)
            p.stdin.close()
            check(p.wait()==0,"encoder failure")
        verify(movie,low)
        movie.replace(dest)


def verify(path,low):
    check((HERE/"script.md").read_text()==script(),"script doesn't match frames")
    meta = json.loads(subprocess.check_output(
        ["ffprobe","-loglevel","error","-show_streams","-show_format","-of","json",str(path)]))
    v,a = meta["streams"]
    check([v["width"],v["height"]]==list(SIZE) and v["r_frame_rate"]=="30/1" and
          v["codec_name"]=="h264" and int(v["nb_frames"])==TIME[-1]==1350 and
          v["pix_fmt"]=="yuv420p","video properties")
    check(a["codec_name"]=="aac" and a["channels"]==1 and int(a["sample_rate"])==SAMPLES,
          "audio properties")
    for item in (v,a,meta["format"]):
        check(float(item["duration"])==45,"timing")
        for value in item.get("tags",{}).values():
            check("/Users/" not in value and "@" not in value and "\\" not in value,"metadata")
    bs = path.read_bytes()
    check(0<bs.index(b"moov")<bs.index(b"mdat") and b"/Users/" not in bs,"container")

    frames = sorted(set([0,30,579,603,1349]+[(x+y)//2 for x,y in zip(TIME,TIME[1:])]))
    vf = "select='"+"+".join(f"eq(n,{i})" for i in frames)+"'"
    errors = []
    with subprocess.Popen(FF+["-i",str(path),"-an","-vf",vf,"-fps_mode","vfr",
                              "-pix_fmt","rgb24","-f","rawvideo","-threads","1","-"],
                          stdout=subprocess.PIPE) as p:
        for i in frames:
            decoded = Image.frombytes("RGB",SIZE,p.stdout.read(SIZE[0]*SIZE[1]*3))
            diff = ImageChops.difference(decoded,render(i,low))
            errors.append(max(ImageStat.Stat(diff).mean))
        check(not p.stdout.read(1) and p.wait()==0,"decode count")
    check(max(errors)<4,"decoded mismatch "+str(errors))
    samples = array("h",subprocess.check_output(FF+["-i",str(path),"-vn","-f","s16le","-"]))
    if __import__("sys").byteorder!="little":
        samples.byteswap()
    check(45*SAMPLES<=len(samples)<45*SAMPLES+1024 and 2000<max(map(abs,samples))<24000,
          "audio length or peak")
    print(f"{path.name} · 45s · {len(bs):,} bytes · {len(frames)} decoded frames · "
          f"maximum per-channel mean error {max(errors):.3f}/255")


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reduced",action="store_true")
    ap.add_argument("--write",action="store_true")
    ap.add_argument("--output",type=Path)
    args = ap.parse_args()
    path = args.output or HERE/("reduced.mp4" if args.reduced else "brief.mp4")
    (encode if args.write else verify)(path,args.reduced)
