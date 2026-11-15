import struct
from unicorn import *
from unicorn.arm_const import *

BASE=""
flash=open(BASE+"flash_original.bin","rb").read()
rom  =open(BASE+"rom_original.bin","rb").read()
ram0 =open(BASE+"ram_original.bin","rb").read()

uc=Uc(UC_ARCH_ARM, UC_MODE_THUMB)
def mmap(a,sz):
    sz=(sz+0xfff)&~0xfff
    uc.mem_map(a,sz)
    return sz
mmap(0x0, len(flash)); uc.mem_write(0x0, flash)
mmap(0x10000000, len(rom)); uc.mem_write(0x10000000, rom)
mmap(0x11000000, 0x2000)                      # GPRAM/CACHE+STACK_SPACE
mmap(0x20000000, len(ram0)); uc.mem_write(0x20000000, ram0)
# peripheral catch-all pages mapped lazily on fault
PERI=set()
DISPATCH_HIT=[]

# ---- addresses ----
F_LOOP=0x18c4
STUBS_NOP=[0x6e2c,0xaf7c,0xcb80,0xbf04,0xa79c,0xcc54,0xcfe4,0xc43c,0x9b60,0xb5f0,0xd684]
POLL=0xb0e4; TX=0xd49a
DISPATCH=0x2980
STATE3=0xb170   # app_rx_ctx_wait_ssi_reg7_or_timeout
A1=0x20000800
CTX=0x20003c48           # g_nfc_session_ctx (v6)
CTX_AUTH=CTX+2           # 0x20003C4A  auth-state flag
GATE=0x20002b95          # off_1E30 NFC-mode gate
KEY=0x20004014           # g_aes_key_sel (transport key)
POLLBUF=0x20003ca3       # dword_1DBC

# plant recognizable secret
SECRET=b"TRANSPORTKEY_16!"
uc.mem_write(KEY, SECRET)
uc.mem_write(GATE, b"\x01")           # NFC read enabled (mode 1)
# zero ctx & a1
uc.mem_write(CTX, b"\x00"*0x100)
uc.mem_write(A1, b"\x00"*0x20)
uc.mem_write(A1+4, b"\x00")           # a1[4] = state 0 (FRESH session; walk 0->3->4)

# ---- APDU queue: (bytes written to pollbuf, note). layout: [0]=framing,[1]=CLA,[2]=INS,[3]=P1,[4]=P2,[5]=Lc,[6..]=DATA
def apdu(b0,cla,ins,p1,p2,lc,data=b""):
    return bytes([b0,cla,ins,p1,p2,lc])+data
Q=[
 ("SEL-app",  apdu(0x02,0x00,0xA4,0x04,0x00,0x02,b"\x3f\x00")),      # sets ctx+3=1 (first select, buf0 in {2,3}, not (INS164&P1==0), Lc!=5)
 ("SEL-file1",apdu(0x02,0x00,0xA4,0x00,0x00,0x02,b"\xE1\x03")),      # INS switch: P1==0,Lc==2,DATA matches 0x9F0 -> *(v6+1)=1
 ("READ-OOB", apdu(0x02,0x00,0xB0,0x03,0xC0,0x10)),                  # READ BINARY P1=3,P2=0xC0 -> ptr=KEY, Lc=16
]
events=[]
auth_writes=[]
tx_log=[]

def read_reg(r): return uc.reg_read(r)
def ret(lr=None):
    if lr is None: lr=uc.reg_read(UC_ARM_REG_LR)
    uc.reg_write(UC_ARM_REG_PC, lr | 1)

poll_i=[0]
def hook_code(uc,addr,size,ud):
    if addr==POLL:
        a1=read_reg(UC_ARM_REG_R0); buf=read_reg(UC_ARM_REG_R1)
        if poll_i[0] < len(Q):
            name,data=Q[poll_i[0]]; poll_i[0]+=1
            uc.mem_write(buf, data)
            events.append(("POLL->%s"%name, "buf=%#x len=%d auth(ctx+2)=%d"%(buf,len(data),uc.mem_read(CTX_AUTH,1)[0])))
            uc.reg_write(UC_ARM_REG_R0, len(data))   # return length>0
            ret()
        else:
            events.append(("POLL-empty","stop; auth(ctx+2)=%d"%uc.mem_read(CTX_AUTH,1)[0]))
            uc.emu_stop()
        return
    if addr==TX:
        ptr=read_reg(UC_ARM_REG_R0); ln=read_reg(UC_ARM_REG_R1)
        try: data=bytes(uc.mem_read(ptr, ln if 0<ln<=64 else 1))
        except: data=b""
        tx_log.append((ptr,ln,data))
        events.append(("TX","ptr=%#x len=%d bytes=%r auth(ctx+2)=%d"%(ptr,ln,data,uc.mem_read(CTX_AUTH,1)[0])))
        uc.reg_write(UC_ARM_REG_R0,0); ret(); return
    if addr==DISPATCH:
        events.append(("!!! AUTH DISPATCH EJECUTADO","pc=%#x  (NO deberia ocurrir pre-auth)"%addr))
        DISPATCH_HIT.append(1)
        uc.reg_write(UC_ARM_REG_R0,0); ret(); return
    if addr==STATE3:
        a1=read_reg(UC_ARM_REG_R0)
        uc.mem_write(a1+1, b"\x0c")   # a1[1]=12 -> activacion ISO14443 completa, state 3->4
        events.append(("STATE3 activacion","a1[1]<-12 (3->4); auth(ctx+2)=%d"%uc.mem_read(CTX_AUTH,1)[0]))
        ret(); return
    if addr in STUBS_NOP:
        uc.reg_write(UC_ARM_REG_R0,0); ret(); return
    if addr==0x1d34:
        events.append(("@0x1d34 READ-BINARY TX site","R0(ptr)=%#x R1(len)=%d"%(read_reg(UC_ARM_REG_R0),read_reg(UC_ARM_REG_R1))))

def hook_authwrite(uc,access,addr,size,value,ud):
    if addr<=CTX_AUTH<addr+size:
        auth_writes.append((uc.reg_read(UC_ARM_REG_PC),value))
        events.append(("!! WRITE ctx+2","pc=%#x value=%#x"%(uc.reg_read(UC_ARM_REG_PC),value)))

def hook_unmapped(uc,access,addr,size,value,ud):
    page=addr&~0xfff
    if page not in PERI:
        PERI.add(page); 
        try: uc.mem_map(page,0x1000)
        except: pass
        events.append(("MAP-fault(periph?)","addr=%#x pc=%#x"%(addr,uc.reg_read(UC_ARM_REG_PC))))
    return True

uc.hook_add(UC_HOOK_CODE, hook_code)
uc.hook_add(UC_HOOK_MEM_WRITE, hook_authwrite, begin=CTX_AUTH, end=CTX_AUTH)
uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED|UC_HOOK_MEM_WRITE_UNMAPPED|UC_HOOK_MEM_FETCH_UNMAPPED, hook_unmapped)

# init regs
uc.reg_write(UC_ARM_REG_SP, 0x20004c00)
uc.reg_write(UC_ARM_REG_LR, 0xfffffff1)
uc.reg_write(UC_ARM_REG_R0, A1)
uc.reg_write(UC_ARM_REG_R1, 0); uc.reg_write(UC_ARM_REG_R2,0); uc.reg_write(UC_ARM_REG_R3,0)

print("initial: ctx+2(auth)=%d  gate(0x20002B95)=%d  key@0x20004014=%r  a1[4]=%d"%(
    uc.mem_read(CTX_AUTH,1)[0], uc.mem_read(GATE,1)[0], bytes(uc.mem_read(KEY,16)), uc.mem_read(A1+4,1)[0]))
print("="*70)
try:
    uc.emu_start(F_LOOP|1, 0, count=2_000_000)
except UcError as e:
    print("UcError:", e, "pc=%#x"%uc.reg_read(UC_ARM_REG_PC))

print("="*70)
for tag,msg in events:
    print("  %-26s %s"%(tag,msg))
print("="*70)
print("RESULT:")
print("  escrituras a ctx+2 (flag de auth) durante toda la sesion:", auth_writes if auth_writes else "NINGUNA")
leak=[t for t in tx_log if t[2]==SECRET or (t[0]<=KEY<t[0]+t[1])]
if leak:
    for ptr,ln,data in leak:
        print("  >>> FUGA CONFIRMADA: TX de %d bytes desde %#x = %r"%(ln,ptr,data))
    print("  >>> auth(ctx+2) en el momento de la fuga = 0  (nunca se autenticó)" if not auth_writes else "  >>> hubo auth")
else:
    print("  no se observó TX de la clave")
print("  nfc_cmd_dispatch_aes_auth ejecutado?:", "SI (fallo)" if DISPATCH_HIT else "NO -> ningun codigo de autenticacion corrio")
