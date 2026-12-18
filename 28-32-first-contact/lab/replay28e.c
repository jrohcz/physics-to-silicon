/* No outside code or response file. Input is the unlabeled vocabulary,
 * the sealed archive of water and the learner's own thermometer sums. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "contest.h"
#include "questions.h"
#include "late.h"
#include "fossil.h"
static int32_t climate_local(void *p,unsigned j,unsigned bit){
    (void)p;(void)j;(void)bit;
    int32_t v;
    if(fread(&v,4,1,stdin)!=1)exit(4);
    return v;
}
static uint32_t when_e(void *p){(void)p;return 0;}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    static Census c;
    Search32 r;
    birth32(&r,&c,6,0);
    for(unsigned j=0;j<367;j++)try32(&r,NULL);
    if(!r.sea || r.record->first_at!=367 || r.record->first!=r.sea)return 2;
    uint32_t seed=(uint32_t)strtoul(argv[1],0,0);
    unsigned block=(unsigned)strtoul(argv[2],0,0);
    static PastE past;
    static AlphabetE a;
    static ChronicleE out;
    if(fread(&a,sizeof(a),1,stdin)!=1 || fread(&past,sizeof(past),1,stdin)!=1)return 3;
    if(a.width>MAX32C || a.delay>=STOPS32C || !legal(r.sea,a.lo) || !legal(r.sea,a.hi))return 5;
    lessons_e(&out,&a,&past,r.sea,block,seed,climate_local,when_e,NULL);
    return !out.valid || fwrite(&out,sizeof(out),1,stdout)!=1;
}
