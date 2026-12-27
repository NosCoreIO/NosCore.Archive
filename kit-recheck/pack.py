import sys,os,gzip,base64
d=sys.argv[1];b=base64.b85encode(gzip.compress(b"".join(b"@@%s %d\n"%(f.encode(),os.path.getsize(os.path.join(d,f)))+open(os.path.join(d,f),"rb").read() for f in sorted(os.listdir(d)) if f.endswith(".tsv")),9)) if 0 else base64.b64encode(gzip.compress(b"".join(b"@@%s %d\n"%(f.encode(),os.path.getsize(os.path.join(d,f)))+open(os.path.join(d,f),"rb").read() for f in sorted(os.listdir(d)) if f.endswith(".tsv")),9))
N=700000
for i in range(0,len(b),N):
    open(os.path.join(d,"part%02d.html"%(i//N)),"w").write("<!DOCTYPE html><title>sweep part %d</title><pre>"%(i//N)+b[i:i+N].decode()+"</pre>")
print(len(b),"chars",(len(b)+N-1)//N,"parts")
