import tkinter as tk
from tkinter import simpledialog as d, messagebox as m
import httpx, re
from pathlib import Path
root=tk.Tk()
root.withdraw()
p=Path.home()/'.openjarvis'/'cloud-keys.env'
while True:
    k=d.askstring('Ultron - Connect NVIDIA','After signing in at build.nvidia.com/settings/keys, generate a key.\nPaste the nvapi- key here. OK tests it with NVIDIA and saves it\nin your local .openjarvis/cloud-keys.env for direct chat.\nCancel keeps local Qwen unchanged.',show='*',parent=root)
    if k is None: break
    k=k.strip()
    if not re.fullmatch(r'nvapi-[A-Za-z0-9_=-]{15,}',k):
        m.showerror('Ultron','Expected an NVIDIA key starting with nvapi-.')
        continue
    try:
        r=httpx.post('https://integrate.api.nvidia.com/v1/chat/completions',headers={'Authorization':'Bearer '+k},json={'model':'nvidia/nemotron-3.5-lightning-30b-a3b','messages':[{'role':'user','content':'Say OK'}],'max_tokens':32},timeout=45,trust_env=False)
        if r.status_code!=200 or not r.json().get('choices'):
            m.showerror('Ultron','NVIDIA test returned HTTP '+str(r.status_code)+'. No changes saved.')
            continue
        s=p.read_text(encoding='utf-8-sig')
        if re.search(r'(?m)^\s*(NVIDIA_API_KEY|ULTRON_PROVIDER)\s*=',s):
            m.showwarning('Ultron','Existing settings found. No changes saved.')
            break
        with p.open('a',encoding='utf-8') as f:
            f.write('\nULTRON_PROVIDER=nvidia\nNVIDIA_API_KEY='+k+'\n')
        m.showinfo('Ultron','NVIDIA test passed and settings saved. Quit Ultron from the tray and reopen the desktop shortcut.')
        break
    except Exception:
        m.showerror('Ultron','Connection or file error. Could not confirm setup.')
        break
