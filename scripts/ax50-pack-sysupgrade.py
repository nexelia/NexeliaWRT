#!/usr/bin/env python3
"""Build the AX50 bank-A-only sysupgrade payload; append OpenWrt metadata afterwards."""
import argparse,hashlib,io,json,os,struct,tarfile,zlib
import lzma
from pathlib import Path

def build(kernel,rootfs,output):
    parts={'kernel':Path(kernel).read_bytes(),'root':Path(rootfs).read_bytes()}
    image=parts['kernel'];root=parts['root']
    if not 64<len(image)<=8*1024*1024 or not 4096<len(root)<=64*1024*1024:
        raise ValueError('AX50 kernel/rootfs size limit exceeded or image truncated')
    header=struct.unpack('>7I4B32s',image[:64])
    magic,hcrc,mtime,size,load,entry,dcrc,os_id,arch,kind,compression,name=header
    hdr=bytearray(image[:64]);hdr[4:8]=bytes(4)
    if magic!=0x27051956 or (zlib.crc32(hdr)&0xffffffff)!=hcrc:
        raise ValueError('Invalid uImage header/checksum')
    if size!=len(image)-64 or (zlib.crc32(image[64:])&0xffffffff)!=dcrc:
        raise ValueError('Invalid uImage payload size/checksum')
    if (os_id,arch,kind,compression)!=(5,5,2,3) or load!=0xa0020000 or entry!=0xa0020000:
        raise ValueError('Expected AX50 Linux/MIPS/LZMA kernel at 0xa0020000')
    # GRX500 U-Boot loads the compressed image at 0x80800000 and expands
    # it to the alias of 0xa0020000. A larger kernel can overwrite the
    # still-unread LZMA input even though the partition size check passes.
    raw=lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(image[64:])
    margin=0x00800000+len(image)-(0x00020000+len(raw))
    if margin < 128*1024:
        raise ValueError('Unsafe AX50 U-Boot LZMA input/output overlap margin')
    if root[:4]!=b'hsqs' or not 96<=struct.unpack_from('<Q',root,40)[0]<=len(root):
        raise ValueError('Expected complete little-endian squashfs rootfs')
    manifest={'format':'ax50-a-v1','board':'tplink,archer-ax50-v1'}
    for key,data in parts.items():
        manifest[key]={'size':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    parts['CONTROL']=b'BOARD=tplink,archer-ax50-v1\n'
    parts['manifest.json']=(json.dumps(manifest,sort_keys=True)+'\n').encode()
    output=Path(output);temporary=output.with_name(output.name+'.tmp')
    epoch=int(os.environ.get('SOURCE_DATE_EPOCH','0'))
    try:
        with tarfile.open(temporary,'w',format=tarfile.USTAR_FORMAT) as tar:
            prefix='sysupgrade-tplink_archer-ax50-v1'
            info=tarfile.TarInfo(prefix+'/');info.type=tarfile.DIRTYPE;info.mode=0o755;info.mtime=epoch
            tar.addfile(info)
            for key,data in parts.items():
                info=tarfile.TarInfo(prefix+'/'+key);info.size=len(data);info.mode=0o644;info.mtime=epoch
                tar.addfile(info,io.BytesIO(data))
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel',required=True)
    parser.add_argument('--rootfs',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    build(args.kernel,args.rootfs,args.output)
