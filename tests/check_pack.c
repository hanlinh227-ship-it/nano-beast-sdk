#include "nb_pack.h"
#include <stdio.h>
#include <string.h>
static uint8_t buf[256*1024+1];
int main(int argc,char **argv) {
    FILE *f; size_t n, size; const uint8_t *data;
    if(argc!=3) return 2;
    f=fopen(argv[1],"rb");
    if(!f) return 2;
    n=fread(buf,1,sizeof(buf),f);
    if(ferror(f)) {fclose(f);return 2;}
    fclose(f);
    if(strcmp(argv[2],"bad")==0) return nb_pack_validate(buf,n)?1:0;
    if(!nb_pack_find(buf,n,"fixture.bin",&data,&size)) return 1;
    if(size!=3||memcmp(data,"abc",3)!=0) return 1;
    if(nb_pack_find(buf,n,"missing",&data,&size)) return 1;
    return 0;
}
