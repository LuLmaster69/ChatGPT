"""Decode a selected project-local music cue into the existing ducked music bus."""
from pathlib import Path
import subprocess
import numpy as np


def load(path, samples, sr=48000, *, offset=0):
    p=Path(path)
    if not p.is_file() or p.suffix.lower() not in {'.wav','.flac','.mp3','.ogg','.m4a'}:
        raise ValueError('supply a local audio cue')
    seek = ["-ss", f"{offset/sr:.9f}"] if offset else []
    data=subprocess.check_output(['ffmpeg','-nostdin','-v','error',*seek,'-i',str(p.resolve()),
             '-map','0:a:0','-vn','-t',f'{samples/sr:.8f}','-ac','2','-ar',str(sr),'-f','f32le','-'])
    sound=np.frombuffer(data,dtype='<f4').reshape(-1,2)[:samples]
    if not len(sound) or not np.isfinite(sound).all() or np.max(np.abs(sound))<1e-5:
        raise ValueError('empty, invalid or silent score')
    return sound


def add(sc,path,gain=1.):
    from nk.music import SR
    signal=load(path,sc.n,SR)
    if len(signal) < sc.n:
        raise ValueError("Music bed ends early. Supply a full track or crossfade timed sections.")
    with sc.on('music'):
        sc.add(0,signal,gain=gain)
    return len(signal)/SR
