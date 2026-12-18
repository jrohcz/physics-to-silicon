#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "late.h"
#include "repeated.h"
static int ok(void){return 0;}
int main(int argc,char **argv){
    if(argc!=2)return 1;
    static Census c;Search32 r;birth32(&r,&c,6,0);
    for(unsigned j=0;j<367;j++)try32(&r,NULL);
    if(!r.sea || r.record->first_at!=367 || r.record->first!=r.sea)return 2;
    static ProofD d;
    uint32_t seed=(uint32_t)strtoul(argv[1],0,0);
    int rc=repeated_d(&d,r.sea,26,91,seed,ok);
    if(rc)return 10+rc;
    return fwrite(&d,1,sizeof(d),stdout)==sizeof(d)?0:3;
}
