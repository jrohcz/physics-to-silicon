#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "origin/soutok/raining.h"
#include "origin/soutok/riverproof.h"
#include "origin/soutok/packet32.h"
static int safe(void){return 0;}
static Rails32 r;
static Show32 reply;
int main(void){
    static const uint64_t sea=0xefbbebfe37ef59efull;
    uint8_t input[8];
    int k;
    while ((k=fgetc(stdin))!=EOF){
        if(k<3 || k>8 || fread(input,1,(size_t)k,stdin)!=(size_t)k)return 1;
        int n=show_rain32(&reply,&r,sea,input,(unsigned)k,safe);
        if(n!=8*(k-2))return 2;
        if(fwrite(reply.sample,sizeof(Water),(size_t)n,stdout)!=(size_t)n)return 3;
    }
    return 0;
}
