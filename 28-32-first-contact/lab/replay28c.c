#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "contest.h"
#include "recur.h"
#include "questions.h"
#include "lagoon.h"
static int32_t observe(void *q,unsigned j,unsigned bit){
    (void)q;(void)j;(void)bit;
    int32_t d;
    if(fread(&d,sizeof(d),1,stdin)!=1)exit(4);
    return d;
}
static uint32_t mark(void *c,unsigned j){(void)c;(void)j;return 0;}
int main(int argc,char **argv){
    if(argc!=4)return 1;
    Census c;memset(&c,0,sizeof(c));
    Search32 r;birth32(&r,&c,6,0);
    uint8_t *d=diary32(&c,0);
    for(unsigned i=0;i<367;i++)try32(&r,d);
    keep32(&c,6,0);
    if(c.which_step!=367 || !c.sea)return 2;
    uint32_t seed=(uint32_t)strtoul(argv[1],0,0);
    unsigned policy=(unsigned)strtoul(argv[2],0,0),pilot=!!atoi(argv[3]);
    static Year out;
    static Bank colony;
    cultivate(&colony,c.sea);
    if(colony.n!=354)return 3;
    watch28c(&out,&colony,c.sea,policy,seed,pilot,observe,mark,NULL);
    return !out.valid || fwrite(&out,624+16*out.half,1,stdout)!=1;
}
