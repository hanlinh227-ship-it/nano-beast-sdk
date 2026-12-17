#include "nb_pack.h"
#include <string.h>
#define MAX_BYTES (256u * 1024u)
#define MAX_ENTRIES 48u
static uint32_t rd32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1]<<8) |
           ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}
static uint32_t crc32(const uint8_t *p, size_t n) {
    uint32_t crc=0xffffffffu;
    while(n--) {
        unsigned b;
        crc^=*p++;
        for(b=0;b<8;b++) crc=(crc>>1)^((crc&1u)?0xedb88320u:0u);
    }
    return crc^0xffffffffu;
}
static int name_ok(const uint8_t *p) {
    size_t i=0;
    for(; i<32 && p[i]; ++i) {
        unsigned c=p[i];
        if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||
             (c>='0'&&c<='9')||c=='_'||c=='.'||c=='-')) return 0;
    }
    if(i==0||i==32||(i==1&&p[0]=='.')||(i==2&&p[0]=='.'&&p[1]=='.')) return 0;
    for(;i<32;++i) if(p[i]) return 0;
    return 1;
}
int nb_pack_validate(const uint8_t *blob, size_t len) {
    const uint8_t *p,*prev=NULL;
    uint32_t count,i;
    size_t plen,end;
    if(!blob||len<20||len>MAX_BYTES) return 0;
    plen=len-16; p=blob+16;
    if(rd32(blob)!=0x4b41504eu||rd32(blob+4)!=2||rd32(blob+8)!=plen||
       rd32(blob+12)!=crc32(p,plen)) return 0;
    count=rd32(p);
    if(count==0||count>MAX_ENTRIES) return 0;
    end=4+(size_t)count*44;
    if(end>plen) return 0;
    for(i=0;i<count;++i) {
        const uint8_t *e=p+4+(size_t)i*44;
        size_t off=rd32(e+32),sz=rd32(e+36);
        if(!name_ok(e)||(prev&&memcmp(prev,e,32)>=0)||off!=end||sz>plen-end) return 0;
        if(crc32(p+off,sz)!=rd32(e+40)) return 0;
        end+=sz; prev=e;
    }
    return end==plen;
}
int nb_pack_find(const uint8_t *blob,size_t len,const char *name,
                 const uint8_t **data,size_t *size) {
    const uint8_t *p;
    uint32_t i,count;
    if(!name||!data||!size||!nb_pack_validate(blob,len)) return 0;
    p=blob+16; count=rd32(p);
    for(i=0;i<count;++i) {
        const uint8_t *e=p+4+(size_t)i*44;
        if(strcmp((const char *)e,name)==0) {
            *data=p+rd32(e+32); *size=rd32(e+36); return 1;
        }
    }
    return 0;
}
