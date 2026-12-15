#!/usr/bin/env python3
"""LAN kid-shout recorder: serve one page, receive WAV uploads via PUT."""
import http.server, socketserver, io, os, sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8737
OUT = os.path.expanduser('~/git/npcf-v-soulx/music/reference-material/takes')
os.makedirs(OUT, exist_ok=True)

PAGE = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>NPCF Kid Shout Recorder</title>
<style>
body{font-family:-apple-system,sans-serif;max-width:520px;margin:40px auto;padding:0 16px;
     background:#111;color:#eee;text-align:center}
button{font-size:22px;padding:18px 36px;margin:10px;border:0;border-radius:14px;
       background:#c62828;color:#fff;width:80%}
button.stop{background:#555}
ul{text-align:left;max-width:420px;margin:20px auto}
li{margin:8px 0} a{color:#7fd4ff}
#status{min-height:24px;color:#9e9}
</style></head><body>
<h1>🎙️ NPCF Kid Shout Recorder</h1>
<p id=status>Ready.</p>
<button id=rec onclick="toggle()">● RECORD</button>
<div id=list></div>
<script>
let mr, chunks, n=0;
async function toggle(){
  const b=document.getElementById('rec'), st=document.getElementById('status');
  if(mr && mr.state==='recording'){ mr.stop(); return; }
  try{
    const stream = await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,
      noiseSuppression:false, autoGainControl:true}});
    mr = new MediaRecorder(stream,{mimeType:'audio/webm'});
    chunks=[];
    mr.ondataavailable=e=>chunks.push(e.data);
    mr.onstop=async()=>{
      stream.getTracks().forEach(t=>t.stop());
      const blob=new Blob(chunks,{type:'audio/webm'});
      n++; const name='take-'+String(n).padStart(2,'0')+'-'+Date.now()+'.webm';
      st.textContent='Saving '+name+'...';
      await fetch('/save/'+name,{method:'PUT',body:blob});
      st.textContent='Saved '+name;
      b.textContent='● RECORD'; b.className='';
      listItem(name);
    };
    mr.start();
    st.textContent='🔴 Recording — shout it!';
    b.textContent='■ STOP'; b.className='stop';
  }catch(e){ st.textContent='Mic error: '+e.message; }
}
function makeName(){return 'take-'+String(++n).padStart(2,'0')+'-'+Date.now()+'.webm'}
const savedNames=[];
function listItem(name){
  savedNames.push(name);
  const url=location.origin+'/save/'+name;
  document.getElementById('list').innerHTML =
    '<h3>Takes ('+savedNames.length+')</h3><ul>'+
    savedNames.map(x=>'<li><audio controls src="'+url.replace(/[^/]*$/,'')+x+
    '" style="width:100%"></audio></li>').join('')+'</ul>';
}
</script></body></html>"""

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header('Content-Type','text/html')
        self.end_headers(); self.wfile.write(PAGE.encode())
    def do_PUT(self):
        if not self.path.startswith('/save/'): self.send_error(404); return
        name = os.path.basename(self.path)
        data = self.rfile.read(int(self.headers['Content-Length']))
        with open(os.path.join(OUT, name), 'wb') as f: f.write(data)
        print(f'saved {name} ({len(data)} bytes)', flush=True)
        self.send_response(201); self.end_headers()
    def log_message(self, *a): pass

with socketserver.TCPServer(('', PORT), H) as s:
    print(f'recorder on :{PORT}, saving to {OUT}', flush=True)
    s.serve_forever()
