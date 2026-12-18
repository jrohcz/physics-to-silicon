/* Pure reconstruction on a second compiler target from the local climate
 * record. No visitor state or real future labels are inputs. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "contest.h"
#include "questions.h"
static int32_t next_delta(void){
    int32_t x;
    if(fread(&x,4,1,stdin)!=1)exit(6);
    return x;
}
static int32_t observed(void *unused,unsigned day,unsigned early){
    (void)unused;(void)day;(void)early;
    return next_delta();
}
static int32_t ending(void *unused,unsigned i,Trial28 *q){
    (void)unused;(void)i;
    q->lead_us=0;
    return next_delta();
}
int main(int argc,char **argv){
    if(argc!=4)return 1;
    Census c;memset(&c,0,sizeof(c));
    Search32 r;birth32(&r,&c,6,0);
    uint8_t *d=diary32(&c,0);
    for(unsigned i=0;i<367;i++)try32(&r,d);
    keep32(&c,6,0);
    if(c.which_step!=367 || !c.sea)return 2;
    uint32_t seed=(uint32_t)strtoul(argv[1],0,0);
    unsigned e=(unsigned)atoi(argv[2]), pilot=!!atoi(argv[3]);
    if(!legal(c.sea,e))return 3;
    Village v={0};
    ask28b(&v,c.sea,seed,e,pilot,observed,ending,NULL);
    return !v.valid || fwrite(&v,24+v.n*sizeof(Trial28),1,stdout)!=1;
}
