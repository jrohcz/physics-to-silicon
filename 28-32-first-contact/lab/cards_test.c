/* No network. A synthetic source cycles through ALL 16 histories/phases
 * for each word. Exercise the exact isolated player of the final image. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "late.h"
static uint64_t inherited;
static uint32_t draw_here;
static int check_heat(void){return 0;}
static uint32_t hardware_draw(void){return draw_here;}
#include "cards.h"
int main(void){
    static Census c;
    Search32 r;
    birth32(&r,&c,6,0);
    for(unsigned j=0;j<367;j++)try32(&r,NULL);
    if(!r.sea || r.record->first_at!=367 || r.record->first!=r.sea)return 2;
    inherited=r.sea;
    static Volume32 v;
    static Writer32 wr;
    catalogue=&v;scribe=&wr;
    if(read32c(scribe,catalogue,inherited,check_heat))return 3;
    if(fwrite(&v.dictionary,sizeof(v.dictionary),1,stdout)!=1)return 4;
    for(unsigned j=0;j<16;j++)for(unsigned k=0;k<16;k++){
        draw_here=16+k;
        if(deal32c())return 5;
        unsigned a=answer32c(v.dictionary.word[j]);
        if(a!=((j>>(k&3))&1u))return 6;
        if(fwrite(&record32c,sizeof(record32c),1,stdout)!=1)return 7;
    }
    return 0;
}
