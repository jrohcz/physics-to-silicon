/* Reconstruct the uninstrumented contestant from the transcribed local
 * thermometer samples and public seed alone. No visitor account input. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "contest.h"
static int32_t climate_read(void *context,unsigned day,unsigned early){
    (void)context;(void)day;(void)early;
    int32_t v;
    if(fread(&v,sizeof(v),1,stdin)!=1)exit(4);
    return v;
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    Census c;
    memset(&c,0,sizeof(c));
    Search32 r;
    birth32(&r,&c,6,0);
    uint8_t *d=diary32(&c,0);
    for(unsigned i=0;i<367;i++)try32(&r,d);
    keep32(&c,6,0);
    if(c.which_step!=367 || !c.sea)return 2;
    uint32_t seed=(uint32_t)strtoul(argv[1],0,0);
    unsigned pilot=!!atoi(argv[2]);
    Account a={0};
    society28(&a,c.sea,seed,pilot,climate_read,NULL);
    return a.detail!=45 || fwrite(&a,16+2*half28(pilot)*sizeof(Day),1,stdout)!=1;
}
