#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "wakes.h"
static int ok(void){return 0;}
int main(void){
    Census c={0};
    Search32 r;
    birth32(&r,&c,6,0);
    uint8_t *d=diary32(&c,0);
    for(unsigned i=0;i<367;i++)try32(&r,d);
    keep32(&c,6,0);
    if(!c.sea)return 2;
    static Past32 check;
    if(trace32(&check,c.sea,ok))return 3;
    return fwrite(&check,sizeof(check),1,stdout)==1?0:4;
}
