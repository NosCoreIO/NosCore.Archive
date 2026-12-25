import struct,sys,os,zlib
C=[0x00,0x20,0x2D,0x2E,0x30,0x31,0x32,0x33,0x34,0x35,0x36,0x37,0x38,0x39,0x0A,0x00]
def dec(a):
    o=bytearray();i=0;n=len(a)
    while i<n:
        b=a[i];i+=1
        if b==0xFF: o.append(13);continue
        l=b&0x7F
        if b&0x80:
            while l>0:
                if i>=n:break
                c=a[i];i+=1;o.append(C[c>>4])
                if l<=1:break
                lo=C[c&15]
                if lo==0:break
                o.append(lo);l-=2
        else:
            for _ in range(l):
                if i>=n:break
                o.append(a[i]^0x33);i+=1
    return bytes(o)
src,dst=sys.argv[1],sys.argv[2]
b=open(src,'rb').read()
if b[:7]==b'NT Data':
    n=struct.unpack_from('<i',b,16)[0];p=21
    for _ in range(n):
        id_,off=struct.unpack_from('<ii',b,p);p+=8
        ds,cs=struct.unpack_from('<ii',b,off+4)
        raw=b[off+13:off+13+cs] if cs else b[off+13:off+13+ds]
        try: d=zlib.decompress(raw)
        except Exception: d=raw
        open(os.path.join(dst,str(id_)),'wb').write(d)
else:
    n=struct.unpack_from('<i',b,0)[0];p=4
    for _ in range(n):
        p+=4;nl=struct.unpack_from('<i',b,p)[0];p+=4
        name=b[p:p+nl].decode('latin1');p+=nl+4
        sz=struct.unpack_from('<i',b,p)[0];p+=4
        open(os.path.join(dst,name),'wb').write(dec(b[p:p+sz]));p+=sz
