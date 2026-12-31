#!/usr/bin/env python3
"""Check compiled MIPS sysfs mode and capability call, optionally packaged parity."""
from pathlib import Path
import struct
import sys

def elf(path):
    data=Path(path).read_bytes()
    assert data[:6]==b'\x7fELF\x01\x02', 'Expected ELF32 big-endian MIPS'
    shoff=struct.unpack_from('>I',data,32)[0]
    size,count,names=struct.unpack_from('>HHH',data,46)
    sections=[struct.unpack_from('>10I',data,shoff+i*size) for i in range(count)]
    def body(s):return data[s[4]:s[4]+s[5]]
    def string(buf,off):return buf[off:buf.index(b'\0',off)].decode()
    strings=body(sections[names]);named={string(strings,s[0]):body(s) for s in sections if s[1]!=8}
    symbols=[]
    for s in sections:
        if s[1]!=2:continue
        namestr=body(sections[s[6]])
        for off in range(s[4],s[4]+s[5],s[9]):
            name,value,length,info,other,index=struct.unpack_from('>IIIBBH',data,off)
            symbols.append((string(namestr,name),value,length,index))
    return sections,body,symbols,named

sections,body,symbols,named=elf(sys.argv[1])
lookup={s[0]:s for s in symbols}
_,value,_,index=lookup['dev_attr_cal_dump']
mode=struct.unpack_from('>H',body(sections[index]),value+4)[0]
assert mode==0o400, f'Unsafe cal_dump mode: {mode:o}'
_,start,length,index=lookup['cal_dump_show']
cap_index=next(i for i,s in enumerate(symbols) if s[0]=='capable')
assert any(s[1]==9 and s[7]==index and any(
    start<=offset<start+length and info>>8==cap_index
    for offset,info in struct.iter_unpack('>II',body(s))) for s in sections), 'No capability check in cal_dump_show'
if len(sys.argv)>2:
    packaged=elf(sys.argv[2])[3]
    for section in ('.text','.data'):
        assert named[section]==packaged[section], f'Packaged {section} differs from reviewed build'
print('PASS compiled cal_dump: 0400 and capability call'+('; packaged code/data match' if len(sys.argv)>2 else ''))
