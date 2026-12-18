/* Replay the complete search. Standard output is a little-endian Census. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
int main(int argc,char **argv){
    (void)argv;
    Census all;
    memset(&all,0,sizeof(all));
    for(unsigned i=0;i<FAMILIES;i++){
        for(unsigned m=0;m<3;m++){
            Search32 s;
            birth32(&s,&all,i,m);
            if(argc>1)s.s=0x5b71e335u+m; /* smoke test only */
            uint8_t *diary=diary32(&all,m);
            for(unsigned j=0;j<(argc>1?512u:STEPS32);j++)try32(&s,diary);
            keep32(&all,i,m);
        }
        if(argc>1)break;
    }
    if(argc>1){
        uint8_t map[128];
        uint64_t sea=all.family[0][0].best;
        unsigned n=repertoire(sea,map);
        for(unsigned e=0;e<128;e++){
            if(!legal(sea,e))continue;
            for(unsigned j=0;j<4;j++){
                if(landed(initial32(sea,j),sea,e)!=((map[e]>>j)&1u))return 2;
            }
        }
        return n==all.family[0][0].best_score?0:3;
    }
    return fwrite(&all,sizeof(all),1,stdout)==1?0:4;
}
