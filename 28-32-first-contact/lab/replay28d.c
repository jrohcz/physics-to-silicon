/* Same decision-making code as the M92p, with three external sources
 * injected: raw thermometer sums, the sender's nine local weathers, time.
 * No external answer key or identity of an operator enters this program. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "contest.h"
#define MAX_LOG 23600u
#define BLOCK_MS 25u
#define TICKS_MS 1000ull
static uint32_t g_tsc_mhz=1;
static uint32_t lottery;
typedef struct {uint16_t sum_core;} Subsample;
typedef struct {
    uint64_t t0;
    uint32_t next;
    Subsample log[MAX_LOG];
} Gauge;
static Gauge g;
static uint8_t pulse[MAX_LOG];
static void step25(Gauge *self,int work){
    unsigned n=self->next++;
    if(n>=MAX_LOG || fread(&self->log[n].sum_core,2,1,stdin)!=1)exit(4);
    pulse[n]=(uint8_t)work;
}
static uint64_t stamp(void){return g.t0+g.next*BLOCK_MS*TICKS_MS;}
static void mfence(void){}
static uint32_t hardware_draw(void){return lottery;}
#include "human.h"
int main(int argc,char **argv){
    if(argc!=4)return 1;
    unsigned mode=(unsigned)strtoul(argv[1],0,0);
    uint32_t seed=(uint32_t)strtoul(argv[2],0,0);
    lottery=(uint32_t)strtoul(argv[3],0,0);
    if(!mode || mode>3)return 2;
    static Census c;
    Search32 r;
    birth32(&r,&c,6,0);
    for(unsigned j=0;j<367;j++)try32(&r,NULL);
    if(!r.sea || r.record->first_at!=367 || r.record->first!=r.sea)return 3;
    meet28d(&g,r.sea,seed,mode);
    if(!meeting.valid || g.next!=size28d(mode))return 5;
    if(fwrite(&meeting,1,sizeof(meeting),stdout)!=sizeof(meeting))return 6;
    if(fwrite(pulse,1,g.next,stdout)!=g.next)return 7;
    return 0;
}
